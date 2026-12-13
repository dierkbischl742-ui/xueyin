# 镜头词 · 光影 · 环境细节（写高质量 MV 提示词的三套词表）

三份原始速查表已结构化进 **`assets/lexicon.json`**（中英双语，`en` 字段可直接拼进 H3 英文骨架）。
来源：用户提供的《AI 视频 20 种镜头词》《光影提示词速查（21 种）》《高级感场景的 4 种细节》。

## 三种用法

| 用法 | 怎么做 | 适合 |
|---|---|---|
| **自动轮转** | `--lexicon` | 整片要"镜头不重复"的 MV 感：第 i 段自动取镜头词 i、光影 i、细节每 3 段换一次 |
| **锁定固定** | `--shot 10 --light 21 --detail 01` | 单镜头数字人/口播式 MV：全片同一机位与光，只靠表演变化 |
| **手工抄写** | 把下面的英文句直接写进 `mv.json` 的 `segments[].prompt` | 精修某几段，或想混搭不在这三张表里的描述 |

```powershell
# 自动轮转（28 段 → 镜头词 1..20 循环、光影 1..21 循环、细节每 3 段换）
python -u mv_build.py oneshot --song 歌.flac --image 图.png --lexicon --name XX --out "G:\XX"

# 锁定：全身 + 黄金时刻 + 薄雾
python -u mv_build.py oneshot ... --lexicon --shot 10 --light 黄金时刻 --detail 01

# 已有项目重刷（保留切段）
python -u mv_build.py prompts --project mv.json --lexicon --force
```

编号和中文名都能用（`--shot 10` 或 `--shot 全身`），也接受英文片段（`--shot full-body`）。

---

## 一、20 种镜头词

| # | 镜头 | 英文句（可直接用） |
|---|---|---|
| 01 | 平视 | an eye-level shot, camera at her eye height, natural perspective, steady framing |
| 02 | 低位仰拍 | a low-angle shot from below, camera tilted up at her, stronger perspective and presence |
| 03 | 高位俯拍 | a high-angle shot from above, camera looking down, showing her inside the space |
| 04 | 顶视 | a top-down shot, camera directly overhead at ninety degrees, flattened geometric composition |
| 05 | 极低仰拍 | an extreme low angle close to the ground, lens tilted steeply upward, exaggerated perspective |
| 06 | 侧后回望 | camera behind and to her side, she turns her head back toward the lens |
| 07 | 特写 | a close-up on her face, details crisp, shallow depth of field, background falling away |
| 08 | 大特写 | an extreme close-up tight on her eyes and lips, almost no background, fine skin texture |
| 09 | 中景 | a medium shot from the waist up, action, expression and space all readable |
| 10 | 全身 | a full-body shot from head to toe, whole figure inside the frame, feet visible |
| 11 | 远景 | a wide shot, she is complete but small in frame, the environment dominating |
| 12 | 大远景 | an extreme wide shot, tiny subject inside a vast environment, strong sense of scale |
| 13 | 倾斜机位 | a Dutch angle, horizon deliberately tilted, unstable tense composition |
| 14 | 主观视角 | a first-person point of view, the camera as her eyes, her hands at the frame edge |
| 15 | 跟拍 | a tracking shot moving with her, she stays steady while the background streams past |
| 16 | 推进 | a slow push-in from a wider framing to a closer one |
| 17 | 拉远 | a slow pull-back from close to wide, revealing the surroundings |
| 18 | 环绕 | a smooth arc orbiting around her, background parallax flowing |
| 19 | 摇臂上升 | a crane rise, the camera lifting smoothly to reveal a wider scene |
| 20 | 升空俯拍 | a vertical rise looking down, she shrinks as the view expands |

**MV 里的取舍**：一条 10 秒只写**一个**核心机位（写两个会互相打架）。
慢歌/叙事段用 `07 08 16 17`（特写、大特写、推近、拉远）；副歌/情绪高点用 `02 05 15 18`（仰拍、极低仰、跟拍、环绕）；
开场用 `11 12` 立空间，收尾用 `17 19 20` 拉远收。

## 二、21 种光影

| # | 光影 | 英文句 |
|---|---|---|
| 01 | 低调光 | low-key lighting with large dark areas, minimal fill and strong contrast |
| 02 | 高调光 | high-key lighting, soft even illumination, bright background, faint shadows |
| 03 | 分割光 | split lighting from one side, half her face lit and half in shadow |
| 04 | 轮廓光 | rim lighting from behind and to the side, outlining hair and shoulders |
| 05 | 底光 | uplight from below, shadows rising up her face |
| 06 | 百叶窗光影 | hard light through venetian blinds, horizontal bands of light and shadow |
| 07 | 火光 | warm flickering firelight, bright close by, darkness beyond |
| 08 | 霓虹光 | magenta and cyan neon light washing her face and the walls |
| 09 | 警灯光 | red and blue emergency lights sweeping alternately |
| 10 | 手电光 | a narrow flashlight beam on her face, darkness holding everything else |
| 11 | 闪电光 | cold white lightning flashes through the rain, brief hard illumination |
| 12 | 紫外荧光 | UV light with fluorescent details glowing against dark surroundings |
| 13 | 水下光 | blue-green underwater light, caustics rippling across her skin |
| 14 | 迪斯科光 | rotating mirror-ball spots drifting across her and the dark floor |
| 15 | 斑驳光 | dappled sunlight through leaves, irregular patches shifting slowly |
| 16 | 蓝调时刻 | blue-hour daylight just after sunset, soft cool ambience |
| 17 | 蝴蝶光 | butterfly lighting from high in front, a small shadow under her nose |
| 18 | 体积光 | volumetric light beams cutting through haze, light path visible in the air |
| 19 | 聚光 | a focused spotlight on her, surroundings pressed into darkness |
| 20 | 剪影 | silhouetted against a bright background, figure kept dark |
| 21 | 黄金时刻 | golden-hour sunlight at a low angle, warm glow on her outline and long shadows |

**情绪配方**（按歌的类型挑 2–3 种轮换，别整片只用一种）：

| 歌的情绪 | 推荐光影组合 |
|---|---|
| 抒情 / 慢歌 / 怀旧 | `01 低调光` → `04 轮廓光` → `16 蓝调时刻` → `21 黄金时刻` |
| 伤情 / 孤独 | `01` + `10 手电光` + `20 剪影` |
| 电子 / 快歌 / 夜店 | `08 霓虹光` + `14 迪斯科光` + `09 警灯光` |
| 古风 / 唯美 | `18 体积光` + `15 斑驳光` + `04 轮廓光` |
| 都市 / 冷感 | `03 分割光` + `16 蓝调时刻` + `06 百叶窗光影` |
| 温柔 / 特写 | `17 蝴蝶光` + `02 高调光` |

## 三、4 种环境细节（"高级感"的关键）

AI 画面显得假，多半是**空气太干净**。补上这四类细节中的一个，质感立刻从"棚拍"变"电影"。

| # | 细节 | 英文句 | 适配场景 |
|---|---|---|---|
| 01 | 薄雾 | thin even haze in the air so side-back light becomes visible beams; haze drifts slowly, never a white wall | 厂房 / 仓库 / 森林 / 长廊 / 舞台 |
| 02 | 浮尘 | a few fine dust motes drifting slowly in a side-back light near the window, separate grains against the dark | 书库 / 老屋 / 旧仓库 / 逆光窗边 |
| 03 | 火花 | a few orange sparks rising and drifting past her cheek, glowing then fading out | 篝火 / 营地 / 夜景 |
| 04 | 逆光雨 | rain lit from behind by a strong source, bright rain streaks on both sides of her body, background kept dark | 雨夜街道 / 树林 / 小巷 |

要点：**薄雾看光束、浮尘看颗粒、火花自身发亮、逆光雨的光源必须在人物身后**。
不要四种一起堆——一段只放一个，否则画面会糊成一片。

## 四、现成配方（照抄就能用）

| 场景需求 | 参数 | 组合效果 |
|---|---|---|
| 竖屏快歌 / 夜店 | `--shot 18 --light 08 --detail 01` | 环绕 + 霓虹 + 薄雾：最"MV"的一档 |
| 慢歌 / 情绪特写 | `--shot 07 --light 01 --detail 02` | 特写 + 低调光 + 浮尘：干净、暗、有空气感 |
| 古风 / 唯美 | `--shot 10 --light 18 --detail 01` | 全身 + 体积光 + 薄雾：仙气与空间感 |
| 都市冷感 | `--shot 09 --light 16 --detail 04` | 中景 + 蓝调时刻 + 逆光雨：雨夜氛围 |
| 温暖回忆 | `--shot 16 --light 21 --detail 02` | 推进 + 黄金时刻 + 浮尘：暖调回忆 |
| 强情绪副歌 | `--shot 02 --light 05 --detail 03` | 仰拍 + 底光 + 火花：压迫与戏剧性 |
| 悬念 / 孤独 | `--shot 11 --light 20 --detail 01` | 远景 + 剪影 + 薄雾：人小景大、孤独感 |
| 纯口播 / 数字人 | `--shot 09 --light 17 --detail 02` | 中景 + 蝴蝶光 + 浮尘：最稳的"人像播报" |

## 五、和"英文骨架"的关系

词表只负责**机位 / 光影 / 环境**三块，脚本拼出来的完整句仍是工作流那套骨架：

```
Use <Picture 1> as the identity, hairstyle, clothing and background reference.   ← 固定
<镜头词>.  <表演句>.  <光影句>.  <细节句>.                                        ← 词库替换
Keep the same person, hairstyle, clothing and background as the reference image.
Stable face and costume, natural micro-expressions, accurate lip sync
driven by the provided source audio.
No cuts, no split screen, no text, no subtitles, no overlays, no extra people.    ← 固定
```

所以词表换得再凶，身份一致性、口型由音频驱动、无字幕无切镜这些底线不会丢。

## 六、自检

- [ ] 每段只有一个核心机位（没把"推近 + 环绕"写在同一段）
- [ ] 光影和这首歌的情绪对得上（慢歌别全用迪斯科光）
- [ ] 环境细节一段只有一个（薄雾/浮尘/火花/逆光雨别混着来）
- [ ] 全身镜头显式写了 `feet visible`（新流爱把全身收成半身）
- [ ] 没有把"字幕/歌词文字"写进提示词
