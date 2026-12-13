---
name: comfyui-mv-maker
description: 一键 MV 制作（MiniMax H3 Ref2VA + SelfLift Avatar 两段式采样 + SOL 稀疏注意力），每段帧数固定为 17n+5（默认 243 帧 = 10.125 秒）。用「一首歌 + 一张人物图」自动切段、逐段生成 24fps 对口型演唱片段（可断点续跑），可先做人声分离用干净人声驱动口型、成片再把音轨合并回整首歌，末段音频末尾补静音、合成时裁掉，最后拼成整支 MV。当用户要做 MV、音乐视频、歌曲演唱视频、数字人唱歌/对口型视频、翻唱成片、多段拼接的演唱短片，或要求「一键把这首歌做成 MV / 每段 17n+5 帧」时使用。
---

# 一键 MV 制作（H3 数字人 · SelfLift 流 · 每段 17n+5 帧）

**输入**：一首歌（mp3/wav/flac）+ 一张人物定妆图（可选歌词 txt / 任意长度）
**输出**：一支整段对口型演唱的 MV（24fps；每段 17n+5 帧；音轨=原曲或人声+伴奏合并；段间零漂移）

一条命令从歌到片：

```
python -u mv_build.py oneshot --song 歌.mp3 --image 定妆.png --name 我的MV --out "G:\我的MV"
```

管线（基于用户工作流 **`H3 双模双采`**：低分先跑 → latent 3D 上采样 1.2× → 换第二个模型再采一遍；本技能已补「源音频注入」用于对口型）：

```
歌曲 ─ffprobe 定时长─> 按 10.125s(243帧, 17n+5) 切窗 ─┐
定妆图 ─/upload/image─> LoadImage(36) ───────────────┼─> 每段一条 H3 工作流（渲染帧恒为 17n+5）
                                                     │     ├ 音频 latent mask=0 → 原声不被重生成，视频按它对口型
                                                     │     ├ 末段窗口超出歌曲末尾 → 音频末尾 apad 补静音
                                                     │     ├ SelfLift：低分前缀(lowres_scale) → 抬分辨率(upscaler) → 高分 tiling
                                                     │     ├ BlockSparseAttention(sol-attn) + MiniMaxChunkFeedForward
                                                     │     └ VRAM_Debug → 本段一解码完就卸模型 + 清缓存
逐段 VHS_VideoCombine ─/history + /view 下载 ────────┘
     └─ ffmpeg：逐段按 out_t 裁掉补静音部分 → concat → 贴原曲或人声+伴奏合并音轨 → <名字>.mp4
```

## 什么时候用

- 「把这首歌做成 MV / 演唱视频 / 数字人唱歌视频」。
- 已有定妆图 + 歌曲，要**多段**拼一支完整的歌。
- 要批量、**可恢复**（中途断掉能续跑）、**帧数可控**（每段 17n+5，不裁成整秒）的演唱片段生产。

不适合：要真实换脸/唇形重演（用专用换脸节点）、要分镜剧情戏（用 `comfyui-short-drama` / `ai-film-director`）、要 15 秒短剧单元。

## 一键三击

```powershell
# 0) 体检：ComfyUI 在线？节点在？模型在（含 SelfLift 上采样）？ffmpeg 在？
python -u mv_build.py doctor --project mv.json

# 1) 一键出片（切段 + 写提示词 + 渲染 + 补静音 + 合成裁尾 + 帧数校验）
python -u mv_build.py oneshot --song 歌.mp3 --image 定妆.png --name 我的MV --out "G:\我的MV"

# 1b) 更准的口型：加 --separate（先分离人声驱动口型，成片音轨再合并回整首歌）
python -u mv_build.py oneshot ... --separate

# 2) 只想先验一段人像和口型（强烈建议：新流单段约 10 分钟）
python -u mv_build.py run --project mv.json --only 1
```

`python -u` 是为了让日志实时可见，别省。

其它常用：

| 想干的事 | 命令 |
|---|---|
| 只切段、不渲染 | `oneshot ... --dry-run` 或 `init --song ... --image ...` |
| 只出工作流 JSON（拖进 ComfyUI 看/改） | `build --project mv.json` → `workflows/segNN.json`（会自动生成补静音音频并用它） |
| 换演出但保留切段 | `prompts --project mv.json --mode auto --force`（英文镜头库重写） |
| 用三套词表刷提示词（镜头×光影×细节） | `prompts --project mv.json --lexicon --force`（可加 `--shot/--light/--detail` 锁定） |
| 全片照抄工作流那条固定英文句 | `prompts --project mv.json --mode auto --force --prompt-style fixed` |
| 让 Qwen 看图写提示词（可选扩展） | `prompts --project mv.json --mode qwen --force`（需 `comfyUI-llama-TE`） |
| 人声分离（口型更准） | `separate --project mv.json`（之后 `run` 自动用人声驱动） |
| 只合并人声+伴奏成音轨 | `scripts\mv_audio.py mix --vocals v.wav --inst i.wav --out mix.wav` |
| 核对合并音轨与原曲 | `scripts\mv_audio.py check --a mix.wav --b 原曲.mp3` |
| 补跑缺的段 / 断点续跑 | `run --project mv.json --only 3,5,7` |
| 重跑已完成段（换了音频/提示词/seed） | `run --project mv.json --redo`（或 `--only 2 --redo`） |
| 渲染没坏、只是拼接失败 | `assemble --project mv.json` |
| 核对每段是不是 17n+5、成片帧数对不对 | `verify --project mv.json` |
| 看排队/进度 | `status --project mv.json` |

`mv.json` 字段全解见 `mv.example.json`；节点级细节见 `references/workflow-spec.md`；提示词怎么写见
`references/prompt-writing.md`；翻车自查见 `references/troubleshooting.md`。

## 17n+5 铁律（这是本技能的定义性约束）

H3 的 `length` 单位是 **24fps 帧数**，且必须满足 `length % 17 == 5`。所以本技能**不在成片里做"凑整到 10.000 秒"的裁剪**：
每段渲染帧数就是 17n+5，段长 = 帧数 ÷ 24，切段网格也按帧走。

| 目标时长 | 吸附后帧（17n+5） | 段长 |
|---|---|---|
| 5s | 124（17×7+5） | 5.167s |
| 8s | 209（17×12+5） | 8.708s |
| **10s（默认）** | **243（17×14+5）** | **10.125s** |
| 12s | 294（17×17+5） | 12.250s |
| 15s | 362（17×21+5） | 15.083s |

公式（脚本 `frames_for()` 与模板 `ComfyMathExpression(71)` 完全一致）：

```
frames = max(5, round(秒*24)) + (5 - max(5, round(秒*24)) % 17) % 17
```

> 原工作流的表达式末尾多一个 `+24`（会变成 `17n+12`）。模板里已经去掉，以保持 17n+5；
> 想恢复原行为见 `references/workflow-spec.md` 的说明。

三条配套规则：

1. **段 i 的音频窗 = [前面各段时长之和, +本段时长)**，与成片时间轴严格对齐 → 段再多也不漂移。
2. **末段补静音**：歌曲长度几乎不可能整除 10.125s，末段窗口会超出歌曲末尾。渲染前脚本用
   `ffmpeg -af apad` 把歌曲补到「所有段长之和」（生成 `<歌名>__pad_to_XXXs.wav`），让 H3 拿到**满长度**
   音频 latent；`build`/`run` 都会自动用它。
3. **合成裁尾**：成片里把补静音那段裁掉（只影响末段，用 `out_t` 控制）。所以
   **渲染帧恒为 17n+5**，**成片帧 = 段长×24**（末段 = 歌曲剩余长度）。

`run` / `assemble` 结束会跑 `verify`：逐段打印「渲染帧（17×n+5）→ 成片期望 / 实际」，
并核对成片总帧数；不在网格或对不上会明确报出来（`--no-verify` 可跳过）。**别手改 `frames` 字段**。

## 人声分离（可选，口型更准）

整首歌的混音里，伴奏、鼓点、和声都会进入 H3 的音频条件，口型会显得"钝"。把**人声**单独抽出来喂给 H3，
口型明显更利落；成片音轨再合并回完整混音，观众听到的还是整首歌。

```powershell
python -u mv_build.py oneshot --song 歌.mp3 --image 定妆.png --separate --name 我的MV --out "G:\我的MV"
python -u mv_build.py separate --project mv.json     # 已有项目：只补分离
python -u mv_build.py run --project mv.json --only 1
```

`separate` 会往 `mv.json` 写三个字段：

| 字段 | 用途 |
|---|---|
| `vocal_audio` | **渲染时 LoadAudio 用的音频**（人声；末段补静音也基于它） |
| `inst_audio` | 伴奏（留档，可单独出纯伴奏版） |
| `mix_audio` | **成片音轨**（人声+伴奏 `amix normalize=0`；没有该字段则用原曲） |

独立脚本：`scripts\mv_audio.py separate|mix|check`。分离跑在 ComfyUI 的 `AudioSeparation` 节点上（GPU），
134–236s 的歌实测 6.6–6.7 秒出结果，三轨时长零偏差，合并音轨峰值/均值与原曲一致。
没有该节点时 `separate` 直接报错并给出装法；`oneshot --separate` 则**回退原曲继续渲染**。

## 提示词：默认走「工作流的英文骨架」

新版工作流节点 42 的提示词是一条固定英文句（六段式结构），本技能以它为骨架，提供四种写法：

| 写法 | 参数 | 效果 |
|---|---|---|
| `auto` + `en`（**默认**） | `--prompt-style auto --prompt-lang en` | 保留「身份锚点 + 口型由音频驱动 + 无字幕无切镜」约束，**只替换镜头/表演/光位/环境**四块，每段一镜、末段收束 |
| `fixed` | `--prompt-style fixed` | 全片**逐字照抄**工作流那条英文句，最稳最保守（适合纯口播） |
| `auto` + `zh` | `--prompt-lang zh` | 中文四要素版（景别+动作+光+环境） |
| `qwen`（可选） | `--prompt-mode qwen` | 用 `QwenTE_ImageInfer` 看图逐段写英文提示词（需额外装 llama-TE + Qwen GGUF） |

英文骨架：

```
Use <Picture 1> as the identity, hairstyle, clothing and background reference.   ← 身份锚点（固定）
<镜头句>  <表演句>  <光位+环境句>                                                  ← 每段变化
Stable face and costume, natural micro-expressions, accurate lip sync
driven by the provided source audio.                                              ← 稳定锁（固定）
<机位句>  No cuts, no split screen, no text, no subtitles, no overlays, no extra people.   ← 固定
```

### 三套词表（写高质量提示词的主力）

`assets/lexicon.json` 收了 **20 种镜头词 / 21 种光影 / 4 种环境细节**（中英双语，`en` 字段直接拼进上面的骨架）：

```powershell
python -u mv_build.py oneshot ... --lexicon              # 自动轮转：段 i 用镜头词 i、光影 i、细节每 3 段换
python -u mv_build.py prompts --project mv.json --lexicon --force   # 已有项目重刷（保留切段）
python -u mv_build.py oneshot ... --lexicon --shot 10 --light 21 --detail 01   # 锁定：全身 + 黄金时刻 + 薄雾
```

编号、中文名（`--shot 全身`）、英文片段（`--shot full-body`）都能用。
脚本拼出来的是：`身份锚点 + 镜头词 + 表演 + 光影 + 细节 + 一致性 + 口型锁 + 负面约束`，
`mv.json` 的 `segments[].prompt_source` 会记成 `lexicon:10/21/01`，一眼看出这三块用了哪条。

完整三张表、情绪配方（抒情/快歌/古风/都市…）、以及 8 组现成参数见
**`references/cinematography-lexicon.md`**。

**新流的构图偏紧**：它在 1.2MP 下倾向给到半身/近景，写 `full shot` 也可能收成半身。
要全身就显式加强：`full body from head to toe, feet visible in frame, the whole figure inside the frame`。

## 实测基线（RTX 5070 Ti 16GB · ComfyUI 0.47.3 · 本机 2026-12）

| 项 | 值 |
|---|---|
| **243 帧（10.125s）单段**，9:16 / 起点 0.6MP → 上采样 1.2× 输出 736×1280，双模各 8 步 | **≈ 522 秒/段（8.7 分钟）** |
| 输出 | `SaveVideo` → h264-mp4 / 24fps / 带 aac 音轨，243 帧 10.125s / 736×1280，单段约 5.4MB |
| 显存（`/history` 节点 200 的报告） | 单段跑完：空闲 6.79GB → **15.44GB**（16GB 卡基本回到干净态） |
| 人声分离（`AudioSeparation`） | 134.96s / 236s 的歌均为 **6.6–6.7 秒** |
| 结论 | **13 段 ≈ 2.3 小时、23 段 ≈ 4 小时**串行；先 `--only 1` 试一段再整片，或按下面旋钮提速 |

提速旋钮（按性价比排）：`--steps` 保持 8 → `lowres_scale 0.4` → `transition_step 3–4` →
`megapixels 1.0` → `ref_image_size match`。别一次全动，每改一项先试一段。

## 运行环境（本机已具备）

- ComfyUI：`http://127.0.0.1:7188`（脚本默认；换机改 `mv.json` 的 `comfyui_url`）。
- Python：系统没有可用 python 时用 ComfyUI 自带解释器
  `G:\ComfyUI_portable_TE_v260619\python_embeded\python.exe`（脚本纯标准库，3.8+ 均可）。
- ffmpeg/ffprobe：`G:\ffmpeg\ffmpeg.exe`（查找顺序：显式参数 → `FFMPEG` 环境变量 → `G:\ffmpeg` → ComfyUI 内置）。补静音依赖 `apad`。
- 必需模型（缺一个就跑不了，`doctor` 会逐项点名）：
  `H3\minimax_h3_hybrid_fl2va_ref2va_b25-49-int8_r.safetensors`（UNET）、
  `H3\Cobijada_H3_Hybrid_Uncensored_pruned_hybrid_int8_convrot_pruned.safetensors`（阶段 2 UNET）、
  `H3\dmad_minimax_h3_4step_full_critic_comfyui.safetensors`（阶段 1 LoRA）、
  `H3\kj_minimax_h3_fl2v_lightx2v_turbo_4step_v0.1_comfy.safetensors`（阶段 2 LoRA）、
  `H3\qwen3vl_32b_minimax_h3_ultra_uncensored_heretic_int8_convrot.safetensors`（CLIP, `type=minimax`）、
  `minimax_h3_video_vae_int8_convrot.safetensors`、`minimax_h3_audio_vae_fp32.safetensors`、
  `taeh3.safetensors`（预览 tiny VAE）、
  `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`（SelfLift 高分上采样）。
- 自定义节点：`h3 扩展`（H3SigmaRefiner / MiniMaxH3SigmaShift / MiniMaxLowVRAMAttention / MinimaxH3LatentUpscaler3D / MiniMaxH3MemoryEfficientSageAttentionPatch）、`easy-use`（cleanGpuUsed）、`comfyui-kjnodes`
  （ModelPreviewOverrideKJ / MiniMaxChunkFeedForward / VRAM_Debug）、`comfyui-videohelpersuite`（VHS_VideoCombine）、
  ComfyUI 0.44+（ModelAttentionBackend / BlockSparseAttention / 音频 VAE 节点）；
  `--separate` 另需 `audio-separation-nodes-comfyui`（`AudioSeparation`）。

## 铁律（写进脚本了，改流程前先读）

1. **每段帧数 = 17n+5，段长 = 帧数/24**（默认 243 帧 = 10.125s）。不要把 240 / 300 这类值直接填进 `length`；
   也不要把原流的 `+24` 加回来（会变成 `17n+12`）。
2. **整片只贴一次音轨**。分段自带的音频在合成时全部 `-an` 丢掉，最后把完整音轨 `-map 1:a` 贴回去
   （原曲，或分离后的 `mix_audio`）。
3. **末段补静音 + 合成裁尾**。超出歌曲末尾的那一小段在渲染时用 `apad` 补满，成片里用 `out_t` 裁掉；
   `segments[].padded` 记录补了几秒。
4. **尾料不碎片化**。余料 < 5.17s 并入前一段（上限 362 帧），仍然 17n+5。
5. **cfg 固定 1.0、steps 固定 8、transition_step 5、lowres_scale 0.5**。这是 SelfLift 的两段式档位：
   `BasicScheduler(51).steps=8` 管总步数，`SelfLiftAvatarH3Sampler(96)` 的 `transition_step` 管低分阶段。
   LoRA 虽是 4 步蒸馏，但两段式要吃满 8 步；降 transition_step 比降 steps 安全。
6. **光圈（`ref_image_size`）**：`max` 身份最像但慢；`match` 快很多、相似度略降。长片先 `match` 试一段。
7. **一段一 seed**（`base_seed + idx`）。同段重跑不改 seed 得到同一结果；换表演改 seed 或提示词。
8. **每段结束清显存**。模板把 `VRAM_Debug(200)` 串在 `VAEDecode(64) → VHS_VideoCombine(65).images` 之间：
   它不是 output node，只有被下游消费才执行，所以本段一解码完就 `empty_cache + gc_collect + unload_all_models`。
   三档：`cleanup=full`（默认）/ `soft`（只清缓存）/ `off`。
9. **模型链顺序别反**：`UNET(55) → LoRA(56) → kitchen attention(57) → ChunkFeedForward(58) →
   BlockSparseAttention(99) → 预览 override(62) → SelfLift 采样器(96)`。
   `MiniMaxChunkFeedForward` 是省显存的关键（chunks 2 / seq_threshold 4096），`sol-attn` 是提速来源。
10. **VHS 的 `frame_rate` 必须显式给**（本机 VHS 视为必填，缺了入队直接 400）。模板已填 24，脚本也会补。

## 交付

- `输出目录/<name>.mp4`：成片（H.264 + AAC 192k，faststart，音轨=原曲或 mix，长度=歌曲长度）。
- `输出目录/segments/segNN.mp4`：每段原片（17n+5 帧 / 自带本段音频，可单独预览）。
- `输出目录/norm/segNN.mp4`：按 `out_t` 裁好的拼接素材（末段会比原片短）。
- `输出目录/<歌名>__pad_to_XXXs.wav`：末段补静音用的渲染音频（可删，重跑会重新生成）。
- `输出目录/<歌名>_vocals.wav` / `_inst.wav` / `_mix.wav`：人声分离产物（`separate` / `--separate` 时）。
- `输出目录/workflows/segNN.json`：每段工作流，可直接拖进 ComfyUI 复现/微调。
- `输出目录/manifest.json` + `mv.json`：每段 prompt/seed/音频窗/渲染帧/成片帧/padded/prompt_id/状态/耗时/显存。
- 报告时写清：总时长、段数、每段帧数（17n+5）、哪一段是尾段（补静音多少、裁掉多少帧）、帧数校验结果、单段耗时。

## 已知坑（详见 troubleshooting.md）

- **单段约 10 分钟**（SelfLift 两段式 + 1.2MP）。23 段 ≈ 4 小时，别按旧流的 2 分钟/段估产能。
- 构图偏紧：新流爱给半身/近景，全身要点名 `head to toe / feet visible`。
- 上传音频失败 → 脚本自动兜底复制进 ComfyUI `input/`（由 `/system_stats` 的 argv 反推路径）。
- 16GB 跑 243 帧 + 1.2MP 会紧；OOM 按 `megapixels 1.0 → ref_image_size match → lowres_scale 0.4` 降。
- 入队 400 时脚本现在会打印服务器返回体（`node_errors` 里的具体 input 名），按提示补 widget。
- 覆盖写 `.py` 偶报 `ReplaceFileW EACCES`（Windows 文件锁）：换文件名或先删再写。
- 别用 `Get-CimInstance Win32_Process` 查 ComfyUI 进程（可能被拒），用 `Get-Process` / `netstat`。
