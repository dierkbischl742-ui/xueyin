# 工作流规格（assets/mv_10s_template.json）

当前主模板 = **`小脸不崩_动态不糊_人物不油_Minimax_H3双模双采工作流`**（用户 2026-12-10 提供）。
它的思路是「低分辨率先跑一遍 → latent 3D 上采样 1.2× → 换第二个模型再采一遍」，
好处是脸不崩、动态不糊、皮肤不油；但**原流是 T2V/FL2V 路线（音频由模型自己生成）**，
做 MV 必须补「源音频注入」，本技能已在模板里加好（见下一节）。

模板族：

| 文件 | 用途 |
|---|---|
| `assets/mv_10s_template.json` | **当前主模板**：H3 双模双采（双 UNET + 双 LoRA + 两次采样 + Latent 上采样 + 源音频注入） |
| `assets/mv_10s_template_selflift.json` | 上一版：SelfLift 两段式（单模型两阶段 + tiling） |
| `assets/mv_10s_template_taomate.json` | 最早那版：TaoMate HD 3 步渐进（最快，约 2 分钟/段） |
| `assets/mv_separate_template.json` | 人声分离 |
| `assets/mv_qwen_prompt_template.json` | Qwen 看图写词（可选） |

换流只需把对应文件复制成 `mv_10s_template.json`；脚本是**按 class_type 自适应**的
（`_find()` 找节点、`flow_defaults()` 按采样器决定默认步数），不用改代码。

## 双模双采结构（当前流）

| 阶段 | 内容 |
|---|---|
| **阶段 1（低分）** | UNET `H3\minimax_h3_hybrid_fl2va_ref2va_b25-49-int8_r` → SageAttentionPatch(89) → LowVRAMAttention(90, head_chunks 4) → LoRA `dmad_..._4step_...`(91, 0.75) → SigmaShift(92, video 12 / audio 3) → kitchen attention(93) → PreviewOverride(40) → `BasicScheduler(beta, 8)` → `H3SigmaRefiner(extra_steps 1, 0.7→0)` → `SplitSigmas(step 6)` → **SamplerCustomAdvanced(37)** |
| **上采样** | `MinimaxH3LatentUpscaler3D(103)`：`scale by multiplier 1.2`、align 32、temporal chunking、force_unload cuda |
| **阶段 2（高分）** | UNET `H3\Cobijada_H3_Hybrid_Uncensored_pruned_hybrid_int8_convrot_pruned` → LoRA `kj_minimax_h3_fl2v_lightx2v_turbo_4step`(94, 0.75) → LowVRAMAttention(97) → SigmaShift(95) → kitchen attention(96) → PreviewOverride(83) → `BasicScheduler(beta, 8)` → `H3SigmaRefiner(0.7→0)` → `SplitSigmas(step 4)` → **SamplerCustomAdvanced(53)** |
| **解码/保存** | VAEDecode(54) → `easy cleanGpuUsed(101)` → CreateVideo(55, fps 24) → SaveVideo(72)；音频 VAEDecodeAudio(57) ← 阶段 2 |
| 显存 | 两处 `easy cleanGpuUsed`（100 在 guider 之后、101 在解码之后）当过路站，段内就把显存还回去 |

## 音频注入改造（本技能加的 6 个节点）

原流没有 `LoadAudio`，音频是模型自己生成的。为了唱指定的歌，模板里补：

```
2004 LoadAudio → 2005 TrimAudioDuration(start_index, duration←2009) → 2006 LTXVAudioVAEEncode(audio_vae←8)
                 → 2007 SolidMask(0) → 2008 SetLatentNoiseMask
2008 → 47(LTXVConcatAVLatent).audio_latent      ← 阶段 2 的音频 latent 锁成源音频
2009 PrimitiveFloat                               ← 本段秒数（脚本填）
```

- 阶段 1 用的是 `MiniMaxH3ReferenceToVideo(16)` 直出的 AV latent（音频未锁），但阶段 2 `denoise=1` 重新生成，
  口型最终由 `47.audio_latent`（源音频）决定 → 实测张嘴与歌声对得上。
- 末段补静音、合成裁尾等逻辑与其它流一致（走 `vocal_audio` / `mix_audio`）。

## 与其它流的参数映射

| 参数 | 双模双采 | SelfLift | TaoMate |
|---|---|---|---|
| 步数 | `BasicScheduler ×2` 都吃 `steps`（默认 8） | `BasicScheduler` 8 | 采样器 `steps` 3 |
| seed | `RandomNoise.noise_seed` | 采样器 `seed` | 采样器 `seed` |
| 起点分辨率 | `megapixels` 0.6（模板默认）→ 上采样 1.2× | 1.2 | 1.0 |
| 清显存 | 原流自带 `easy cleanGpuUsed`（脚本不动它） | 脚本插 `VRAM_Debug` | 脚本插 `VRAM_Debug` |
| 输出 | `SaveVideo` / 736×1280 | `VHS_VideoCombine` | `SaveVideo` |

## 必需模型（缺一即报 "Missing model"）

| 槽位 | 文件夹 | 文件 |
|---|---|---|
| UNET（阶段 1） | `models/diffusion_models` | `H3\minimax_h3_hybrid_fl2va_ref2va_b25-49-int8_r.safetensors` |
| UNET（阶段 2） | `models/diffusion_models` | `H3\Cobijada_H3_Hybrid_Uncensored_pruned_hybrid_int8_convrot_pruned.safetensors` |
| LoRA（阶段 1） | `models/loras` | `H3\dmad_minimax_h3_4step_full_critic_comfyui.safetensors`（strength 0.75） |
| LoRA（阶段 2） | `models/loras` | `H3\kj_minimax_h3_fl2v_lightx2v_turbo_4step_v0.1_comfy.safetensors`（strength 0.75） |
| CLIP | `models/text_encoders` | `H3\qwen3vl_32b_minimax_h3_ultra_uncensored_heretic_int8_convrot.safetensors`（`type=minimax`） |
| 视频 VAE | `models/vae` | `minimax_h3_video_vae_int8_convrot.safetensors` |
| 音频 VAE | `models/vae` | `minimax_h3_audio_vae_fp32.safetensors` |
| 预览 tiny VAE | `models/vae_approx` | `taeh3.safetensors`（`ModelPreviewOverrideKJ.tiny_vae`） |
| 高分上采样 | SelfLift 自己的枚举 | `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors` |

`doctor` 会逐项核对（含上采样那项，它不在 `VAELoader` 列表里，走 `SelfLiftAvatarH3Sampler.upscaler_model` 枚举）。

## 节点链与脚本填值点

| id | class_type | 作用 | 脚本填的 widget |
|---|---|---|---|
| 34 | LoadAudio | 整首歌 | `audio` |
| 36 | LoadImage | 定妆图 | `image` |
| 85 | TrimAudioDuration | 取本段音频窗 | `start_index`（秒）、`duration`（本段秒数） |
| 38 / 40 / 39 | LTXVAudioVAEEncode / SolidMask(0) / SetLatentNoiseMask | 源音频 → audio latent，原声不被重生成 | – |
| 41 / 43 | LTXVSeparateAVLatent / LTXVConcatAVLatent | 拆 video latent、拼 AV latent | – |
| 42 | MiniMaxH3ReferenceToVideo | ref2va 条件 + AV latent | `prompt`、`ref_image_size` |
| 61 | ResolutionSelector | 分辨率（`aspect_ratio` + `megapixels` + 32 对齐） | `aspect_ratio`、`megapixels` |
| 201 | PrimitiveFloat | 本段秒数（喂帧数公式） | `value` |
| 71 | ComfyMathExpression | 秒 → 帧（**17n+5**） | –（`values.a` ← 201） |
| 55 | UNETLoader | H3 hybrid int8 | – |
| 56 | LoraLoaderModelOnly | dmad 4 步 LoRA，strength 1.0 | – |
| 57 | ModelAttentionBackend | `comfy kitchen attention` | – |
| 58 | MiniMaxChunkFeedForward | chunks 2 / seq_threshold 4096（省显存） | – |
| 99 | BlockSparseAttention | SOL 稀疏注意力（`sol-attn`, tau 1.3, 20%→100%, min_tokens 12288） | – |
| 62 | ModelPreviewOverrideKJ | 采样预览（`tiny_vae=taeh3`） | – |
| 50 | KSamplerSelect | `euler`（SelfLift 只吃 Euler） | – |
| 51 | BasicScheduler | `simple` 调度；**总步数** | `steps`（默认 8） |
| 96 | **SelfLiftAvatarH3Sampler** | 两段式采样：低分前缀 → 分辨率抬升 → 高分 tiling | `seed`、`cfg`、`lowres_scale`、`transition_step` |
| 77 | ConditioningZeroOut | 负条件（cfg=1） | – |
| 63 / 64 | LTXVSeparateAVLatent / VAEDecode | 拆 AV、解码视频 | – |
| 200 | VRAM_Debug | **每段跑完清显存**（脚本新增） | `empty_cache`/`gc_collect`/`unload_all_models` |
| 65 | VHS_VideoCombine | 落盘（h264-mp4, crf 12, yuv420p） | `filename_prefix`、`frame_rate` |

链路顺序：`UNET(55) → LoRA(56) → kitchen attn(57) → ChunkFeedForward(58) → BlockSparse(99) → 预览 override(62) → SelfLift 采样器(96)`，别反。

## 帧数与时长（最关键的一条）

`MiniMaxH3ReferenceToVideo.length` 的单位是 **24fps 帧数**，且必须满足 `length % 17 == 5`。
模板里的表达式（**已去掉原流的 `+24`**）：

```
max(5, round(a * 24)) + (5 - (max(5, round(a * 24)) % 17)) % 17
```

`a` 来自 `PrimitiveFloat(201)`＝本段音频秒数，`length` 取 `ComfyMathExpression(71)` 的 INT 输出。

| 目标秒数 | 帧（17n+5） | 段长 |
|---|---|---|
| 5 | 124（17×7+5） | 5.167s |
| 8 | 209（17×12+5） | 8.708s |
| **10** | **243（17×14+5）** | **10.125s** |
| 12 | 294（17×17+5） | 12.250s |
| 15 | 362（17×21+5） | 15.083s |

脚本侧：

- `frames_for(秒)` → 17n+5，写进 `201.value` 与 `segments[].frames`；
- `segments[].out_t` = min(段长, 歌曲长 − 段起点)，`out_frames` = round(out_t×24)；
- `segments[].padded` = 段长 − out_t（末段需要补静音的秒数）；
- `verify_frames()` 逐段打印「渲染 N 帧（17×k+m）→ 成片期望/实际」。

原流的 `+24` 会让每段变成 `17n+12`。想恢复原行为：把模板 `71.expression` 的 `% 17` 改回 `% 17+24`
（此时脚本的帧数校验会标 ⚠，因为不再满足 17n+5）。

## SelfLift 两段式（决定速度与显存）

`SelfLiftAvatarH3Sampler` 不是普通采样器，它做「低分辨率前缀 + 分辨率抬升 + 高分 tiling」：

| 参数 | 默认 | 含义 |
|---|---|---|
| `lowres_scale` | 0.5 | 低分前缀的空间比例（论文 0.5）；调小更快更省，但细节少 |
| `transition_step` | 5 | 低分阶段用几步去噪（论文 8 步里用 6）；降到 3–4 更快 |
| `steps`（节点 51） | 8 | 总 NFEs；LoRA 是 4 步蒸馏，但两段式要吃满 8 |
| `upscaler_model` | `minimax_h3_latent_upscaler_3d_conv_v1_bf16` | 分辨率抬升用的 latent 上采样器 |
| `highres_tiling` / `tiling_mode` | true / manual | 高分阶段切 tile 跑，`tiling_tiles=4`；`auto` 会按显存自动加 tile |
| `highres_tiling_mode` | spatial | `spatial` 最省；`global_stream` 需要原生 SLA/sol-attn；`global` 更费显存 |
| `highres_token_chunk` | 4096 | 高分阶段 token 分块 |
| `highres_weight_cache_gb` | 4 | 权重缓存上限（GB） |
| `w_min` / `w_max` / `rho` | 0.5 / 1 / 0 | 两段之间的权重过渡曲线 |

显存吃紧时按这个顺序降：`highres_tiling_mode` 保持 `spatial` → `tiling_tiles` 增到 6–8 →
`highres_weight_cache_gb` 降到 2 → `lowres_scale` 0.4 → `megapixels` 1.0。
别先动 `steps`（8 是这流的档位）。

## 每段结束清显存（节点 200）

```json
"200": {"class_type": "VRAM_Debug",
        "inputs": {"empty_cache": true, "gc_collect": true, "unload_all_models": true,
                   "any_input": ["64", 0]}},
"65":  {"class_type": "VHS_VideoCombine", "inputs": {"images": ["200", 0], ...}}
```

- `VRAM_Debug` 不是 output node，只有被下游消费才执行；串在 `VAEDecode → VHS.images` 之间保证
  **本段一解码完就腾显存**（两段式 + tiling 之后显存压力最大，正好在这时回收）。
- 它的 `any_output` 是 `*` 通配，能直连 `VHS_VideoCombine.images`（IMAGE）。
- 结果回到 `/history` 的 `outputs["200"]["text"]`（`空闲前x空闲后`），脚本打印并存进 manifest 的 `vram`。
- 三档（`mv.json` 的 `cleanup`）：`full`（默认）/ `soft`（只清缓存不卸模型）/ `off`（不插节点）。

## 为什么不会音画漂移

- 段 i 用 `TrimAudioDuration(start_index=Σ前面段长, duration=本段段长)` 取原曲对应窗口，
  音频 latent 走 `mask=0`（保留原声），视频被这段音频条件出来 → 段内口型精确同步。
- 段长 = 帧数/24，成片时间轴与音频窗同源。
- 段内自带音频在合成时全部 `-an` 丢弃，成片音轨只贴一次（原曲，或人声分离后的 `mix`）。
- 末段超出歌曲末尾的那 `padded` 秒：渲染时 `apad` 补静音，合成时按 `out_t` 裁掉。

## 速度旋钮（16GB / 5070 Ti 取向）

| 旋钮 | 默认 | 更快 | 更保真 |
|---|---|---|---|
| `megapixels` | 1.2 | 0.9–1.0 | 1.2+ |
| `ref_image_size` | `max` | `match` | `max` |
| `lowres_scale` | 0.5 | 0.4 | 0.6 |
| `transition_step` | 5 | 3–4 | 6 |
| `highres_tiling_mode` | `spatial` | 同 | `global_stream`（需原生 SLA） |
| `steps` | 8 | 不建议降 | – |

## 变体

- **想回退旧流（TaoMate HD 3 步，跑过 3 支 MV、单段约 2 分钟）**：
  把 `assets/mv_10s_template_taomate.json` 覆盖成 `assets/mv_10s_template.json`，
  脚本里节点常量需要相应改回（旧常量见 git 历史/SKILL 旧版），或直接用备份包。
- **要 15 秒一段**：`init --seg 15`（362 帧）；两段式越长越吃显存。
- **要纯伴奏版**：`separate` 后用 `_inst.wav` 当 `mix_audio` 重新 `assemble`（不重渲）。
- **要中文歌词烧字幕**：`mv.json` 填 `"subtitles": "path\\subs.ass"`，`assemble` 会走 `subtitles=` 滤镜重编码。
