# 翻车自查

先记住三个只读探针（PowerShell，端口按 `mv.json` 的 `comfyui_url` 改）：

```powershell
Invoke-RestMethod http://127.0.0.1:7188/system_stats            # 活着吗、显存多少
Invoke-RestMethod http://127.0.0.1:7188/queue | ConvertTo-Json -Depth 4
Invoke-RestMethod http://127.0.0.1:7188/history/<prompt_id> | ConvertTo-Json -Depth 6
```

## 0. 先跑体检（比逐个猜快）

```powershell
python -u mv_build.py doctor --project mv.json
```

它一次检查：ComfyUI 是否在线（版本/GPU/空闲显存）、**每个核心节点 class_type 是否存在**
（ModelAttentionBackend / BlockSparseAttention / MiniMaxH3ReferenceToVideo / TaoMateHDProgressiveSampler / VRAM_Debug …）、
三个 loader 的模型名是否真在服务器清单里、ffmpeg/ffprobe、歌曲与参考图路径。
结论是「可以开跑」才继续；带 `[X]` 的行照后面各节处理。

## 1. 入队被拒（`/prompt` 返回 400，脚本报「入队被拒」）

看返回体里的 `node_errors`，逐项对：

| 报错关键字 | 原因 | 处理 |
|---|---|---|
| `value not in list` + `unet_name/clip_name/lora_name/vae_name` | 模型文件名不对/没装 | 对比 `references/workflow-spec.md` 的清单，用 `models/<类别>` 下的真实相对路径 |
| `value not in list` + `aspect_ratio` | 分辨率比例名写错 | 必须是 ComfyUI 下拉里的原文，如 `4:3 (Standard)`、`9:16 (Portrait)` |
| `Required input is missing` | 脚本改过模板，断了线 | 用 `assets/mv_10s_template.json` 原版重来，别手改节点 id |
| `Cannot execute because node X does not exist` | 缺自定义节点 | 装 `ComfyUI-TaoMateHD`、`comfyui-kjnodes`；ComfyUI 需 ≥0.44（音频 VAE / BlockSparseAttention） |
| `invalid audio file` / 找不到音频 | 歌没进 `input/` | 重跑 `run`（会自动上传）；或手拷进 `ComfyUI/input/` |

## 2. 上传失败

脚本先试 `POST /upload/image`（multipart，音频也走这个口），失败会自动兜底：
从 `/system_stats` 的 `argv[0]`（main.py 路径）反推 `input/` 目录直接复制。日志会打 `[兜底]`。
两条路都失败时：多半是 ComfyUI 跑在别的机器（`--listen` 远程），手拷到那台机器的 `input/` 即可。

## 3. 显存不够（`CUDA out of memory` / 卡在采样后段）

模板默认已带"每段结束清显存"节点（`VRAM_Debug`，节点 40，`cleanup: full`）。如果还爆：

0. 确认清理节点真的跑了：`/history/<pid>` → `outputs["40"]["text"]` 有 `空闲前x空闲后` 才算执行；
   没有这个键说明节点被跳过（模板被改过、或 `SaveVideo.video` 没接回 40 的 `any_output`）。
   想让它更狠可以换成 `DeepVRAMCleanup`（见 workflow-spec）。
1. `mv.json` → `"megapixels": 0.7`（4:3 大约 1008×768）
2. `"ref_image_size": "match"`（参考 token 不再参与每一步，省得最多）
3. `"low_scale": 0.5`（低分预热更省）
4. 别动 `steps`（3 是官方蒸馏值，降到 2 直接崩质量）

注意 `cleanup: full` 每段都会卸模型，下一段要重新加载——**段数多时这是纯等待**。
整片跑 `full`、调试单段时想快就临时 `"cleanup": "soft"`（只清缓存不卸模型）。

跑前先腾显存：别的工程跑完没释放时，先 `POST /free {"unload_models":true,"free_memory":true}` 或重启 ComfyUI。

## 4. 段渲染成功但下载不到视频

`/history/<pid>` 的 `outputs` 里没有 `videos` 字段：

- 看 `SaveVideo` 的 `format.codec` 是否被改成 `none`（会产出裸流没有容器）。模板是 `auto`。
- 或者文件落在 `temp/`：把 `/view?filename=..&type=temp` 也试一遍。
- `first_output()` 会依次找 `videos → gifs → images`，所以真的没文件就是没产出。

## 5. 成片音画/段间不对

- **整片音轨只该贴一次**。若你手动给每段贴了音频再 concat，误差会累积（每段多 0.125s，20 段就差 2.5 秒）。
  正确做法就是脚本的：分段 `-an` → concat → `-map 1:a` 贴完整原曲。
- **段接缝跳变**：两段的 prompt 差异过大（换装/换场景）。改成同空间、同服装、只换景别。
- **口型延迟半拍**：检查 `segments[].audio_start` 是否被手动改过（应与 `(idx-1)*segment_seconds` 一致）；
  尾巴段允许 `audio_start = 歌曲时长 - audio_dur`（借窗），`out_ss` 必须等于 `audio_dur - out_t`。

## 6. ffmpeg 相关

- `ffmpeg 不在 PATH`：脚本会自动找 `G:\ffmpeg\ffmpeg.exe` 与 ComfyUI 内置；也可 `mv.json` 填 `"ffmpeg": "D:\\tools\\ffmpeg\\bin\\ffmpeg.exe"`。
- `concat` 报 `No such file`：路径里有 `#`、`'`、中文时，脚本用 `ffconcat version 1.0` + `file '<绝对路径>'`，若仍失败就先把输出目录换到纯英文无空格路径。
- `subtitles=` 滤镜报错：`.ass` 路径里的反斜杠要转义，或改用正斜杠；滤镜需要 libass 版 ffmpeg（gyan.dev full build 有）。

## 7. Windows 文件锁（`ReplaceFileW ... EACCES`）

覆盖写 `.py`/`.json` 偶尔被占（WebView/编辑器/杀软）。处理：写新文件名，或 `Remove-Item` 后重写。
脚本写 `manifest.json` 用 `write_text` 直接覆盖，一般不受影响。

## 8. 队列卡住 / 任务不结束

- `status` 看是"运行中"还是"等待中"；等待中说明前面还有别的任务。
- 采样中途取消要发 `/interrupt`，但长步进可能不响应；最稳是重启 ComfyUI。
- 重启后 `/queue` 和 `/history` 会清空 → 用 `manifest.json` 里的 `prompt_id` 已查不到，直接 `run --only <缺的段>` 重跑。

## 9. 断点续跑（中断/关机/崩溃后）

`run` 会读 `manifest.json`：`status == done` 且 `segments/segNN.mp4` 存在的段自动跳过。

```powershell
# 只补缺的段
python -u mv_build.py run --project mv.json --only 3,5,7
# 全部重画（换 seed 或换 prompt 后）
# 先把 mv.json 里相关段的 status 改回 new，或删掉 segments/segNN.mp4
# 只重新合成，不重渲染
python -u mv_build.py assemble --project mv.json
```

## 10. 帧数校验报偏差（就算术题不对）

`run` / `assemble` 结束会打印：

```
帧数校验（每段 17n+5）：通过
  第01段 渲染 243 帧（17×14+5）→ 成片期望 243 帧 / 实际 243 帧 OK
  第17段 渲染 294 帧（17×17+5）→ 成片期望 270 帧 / 实际 270 帧 OK  裁尾 24 帧（补静音部分）
  成片   期望 4158 帧 / 实际 4158 帧 OK（段成片帧合计 4158）
```

| 现象 | 原因 | 处理 |
|---|---|---|
| 「渲染帧不在 17n+5 网格」 | 手改过 `frames`，或用了旧版 `mv.json`（240 帧时代） | 重跑 `init` 生成新项目；或把该段 `frames` 改回 `frames_for(段长)` |
| 段「实际」= 渲染帧而不是成片帧 | `norm/` 里没有该段（`assemble` 没跑成功），读的是 `segments/` 原片 | 重跑 `assemble`；看报错 |
| 末段「成片期望」比渲染帧少 | 正常：那是补静音部分被裁掉（`padded > 0`） | 无需处理；`segments[].padded` 记录了补了几秒 |
| 末段少了/多了 1–2 帧 | `out_t` 被手改成非 `帧数/24` 的值 | 让脚本算，别手改 `out_t` |
| 成片少几帧 | concat 时某段缺文件被跳过 | 查 `concat.txt`；缺段先 `run --only <缺的>` |
| 成片多出静音尾巴 | 补静音音频被当成了成片音轨（不会：成片音轨永远是原曲） | 检查是否手改 `assemble` 的 `-i` 输入 |

`--no-verify` 只是跳过校验、不改行为；不要靠它交付。

## 11. 耗时与产能估算（RTX 5070 Ti 16GB，243 帧/段）

- 单段 10 秒：`ref_image_size=max` 明显慢于 `match`，第一批跑完先看 `manifest.json` 里每段 `elapsed` 再排产。
- 一支 3 分钟歌 ≈ 18 段，串行渲染；想快就 `match` + `megapixels 0.7` 先出小样，满意后用 `max` 重跑关键段。
- 队列是串行的：fire-all 只是排好队，不会并行挤爆显存。

## 12. 想先验证管线再整片跑

```powershell
python -u mv_build.py doctor  --project mv.json               # 环境/节点/模型
python -u mv_build.py build   --project mv.json               # 只出 JSON
python -u mv_build.py run     --project mv.json --only 1      # 只渲第 1 段
python -u mv_build.py verify  --project mv.json               # 帧数对不对
```
第 1 段下片后单独看一眼 `segments/seg01.mp4`（243 帧 / 自带本段音频），确认人像、口型、画质再整片跑。

## 13. 人声分离（`separate` / `--separate`）

| 报错/现象 | 原因 | 处理 |
|---|---|---|
| `服务器上没有 AudioSeparation 节点` | 没装分离节点包 | 装 `audio-separation-nodes-comfyui`（或升级 ComfyUI ≥0.44）后重试；`oneshot --separate` 会自动回退原曲继续 |
| 第一次分离等很久 | 节点在下载分离模型 | 正常，等一次即可（本机 236s 歌实测 6.7s，模型已缓存） |
| 分离耗时随歌长暴涨 | `chunk_length` 太小、chunk 太多 | 调大 `--chunk-length`（默认 10s），`--chunk-overlap` 保持 0.1 |
| 人声里还有伴奏残留 | 分离模型对电子/和声密集的曲子偏弱 | 换 `--fade half_sine`，或换更强的 UVR 模型节点；对"驱动口型"来说少量残留通常无感 |
| 合并后整体音量变小 | 用了 `amix` 默认归一化 | 脚本已用 `normalize=0`；自己拼务必带上 |
| 合并音轨与原曲时长不一致 | 分离输出被裁过 | `python -u scripts\mv_audio.py check --a mix.wav --b 原曲.mp3` 看时长差（应 <0.05s） |
| 成片音轨还是原曲 | `mv.json` 里没有 `mix_audio` | 加过 `--no-mix` 就是这样；去掉它重跑 `separate` |

`separate` 只写 `mv.json` 的 `vocal_audio`/`inst_audio`/`mix_audio`，**不会自动重渲染**；
已渲过的段要换成人声驱动，必须 `run --redo`（或删掉对应 `segments/segNN.mp4`）重跑。

## 14. 新流（SelfLift）特有的坑

| 现象 | 原因 | 处理 |
|---|---|---|
| 入队 400 `Required input is missing: frame_rate` | `VHS_VideoCombine` 在本机把 `frame_rate` 视为必填，而原流没写 | 模板已补 `frame_rate: 24`，脚本也会兜底；自己改模板时别删 |
| 单段要 10 分钟上下 | SelfLift 是两段式（低分前缀 + 抬分辨率 + 高分 tiling），8 步 + 1.2MP | 正常。提速：`lowres_scale 0.4` → `transition_step 3` → `megapixels 1.0` → `ref_image_size match` |
| 写 `full shot` 却出半身/近景 | 新流在 1.2MP 下倾向紧构图 | 显式写 `full body from head to toe, feet visible in the frame, the whole figure inside the frame` |
| 段与段之间画面风格跳 | `seed` 或 `prompt` 差异过大 | 同上：固定服装/场景/光位描述，只换景别；或统一 `prompt_style fixed` |
| OOM | 1.2MP + tiling 吃显存 | 按 `megapixels 1.0 → ref_image_size match → lowres_scale 0.4 → highres_weight_cache_gb 2` 顺序降 |
| 想回退到旧 TaoMate 流 | — | `assets/mv_10s_template_taomate.json` 覆盖主模板 + 改回脚本节点常量（旧流单段约 2 分钟） |

## 15. `prompts --mode qwen` 不通

| 报错 | 原因 | 处理 |
|---|---|---|
| `服务器上没有 QwenTE_ImageInfer` | 没装 `comfyUI-llama-TE` | 装它，或改用默认 `--mode auto`（离线镜头库） |
| 入队被拒 + `主模型/视觉投影mmproj` | Qwen GGUF 路径不对/没下 | 改 `assets/mv_qwen_prompt_template.json` 里节点 32 的两个文件名（相对 `models/` 的路径） |
| `Qwen 有输出但没有文本` | `PreviewAny(28)` 没接到 `31`，或模板被改 | 用原版模板；确认 `28.source ← 31` |
| 每段都要等很久 | `生成后自动卸载模型=true` 让每段重新加载 9B | 保持 `true`（省显存）；嫌慢就在模板里设 `false`，但**必须**在渲染前把 Qwen 显存腾出来（`POST /free`） |
| 提示词里带 `think` 分析文本 | `输出think块=true` | 保持 `false` |
| 显存不足 | 9B 与 H3 抢卡 | 只用 `--mode qwen` 先把提示词写完，再 `run`；两件事不要同时排队 |

