# 每段 10 秒的演唱提示词怎么写

这一段是全片质量的分水岭。脚本只负责切歌、排队、拼片；**演出由提示词决定**。

> 机位、光影、环境细节要更专业的词，直接查 **`cinematography-lexicon.md`**（20 镜头词 / 21 光影 / 4 细节，
> 各带英文句与情绪配方），或用 `--lexicon [--shot 10 --light 21 --detail 01]` 让脚本自己组合。

## 一条铁律：一段 = 一个镜头 + 一个表演节拍

10 秒里不要塞三个镜头。写「谁在什么空间、以什么景别、做什么演唱动作、光怎么变、镜头怎么走」。
音轨、口型、节奏由本段音频驱动。关于口型有个**容易搞反的点**：

- ✅ 用户工作流的官方写法是 `accurate lip sync driven by the provided source audio` —— 它把因果**交给音频**，
  是「声明依据」而不是「命令模型去画嘴」，实测稳定，本技能照抄这句。
- ❌ 会翻车的是「嘴型必须完全精确」「对口型要完美」「mouth shapes must match」这类**强指令**——
  模型会分心去雕嘴，脸反而变形。

## 默认写法：工作流的英文骨架（`--prompt-style auto --prompt-lang en`）

新版工作流节点 8 就是一条固定英文句，本技能把它拆成「固定骨架 + 每段可换的四块」，逐段拼出来：

```
Use <Picture 1> as the identity, hairstyle, clothing and background reference.   ← 固定：身份锚点
<镜头句>. <表演句>. <光位+环境句>.                                                ← 每段换
Stable face and costume, natural micro-expressions, accurate lip sync
driven by the provided source audio.                                              ← 固定：稳定锁
<机位句>. No cuts, no split screen, no text, no subtitles, no overlays, no extra people.  ← 固定
```

八条镜头（`SHOT_LIBRARY_EN`，见 `scripts/mv_build.py`，按段循环，末段自动换成收束版）：

| 段序 | 镜头句（节选） | 表演/光位要点 |
|---|---|---|
| 1 | medium close-up, lens pushing in very slowly | 抬眼、肩随拍起伏；上方柔光、一侧脸入影 |
| 2 | medium shot, stepping half a pace closer | 拨发丝、手在胸前抬；主光变暖、暖轮廓 |
| 3 | side close-up, camera arcing a quarter circle | 仰头唱高音、掌贴胸；冷背光+暖补光 |
| 4 | full-body wide, slightly low angle, camera locked off | 原地转身；顶光冷暖切换、地面条纹反射 |
| 5 | close-up from slightly above eye level | 半闭眼低声唱、唇缓开；单侧硬光、半脸入暗 |
| 6 | medium close-up over her shoulder | 转头看镜头、前一步、指点锁骨；冷环境光+暖主光 |
| 7 | half-body, framing off to the side, camera locked off | 双手小幅律动、仰头再低回；下方柔填光+冷勾边 |
| 8 | medium shot, camera drifting backwards slowly | 情绪高点前倾、锁住镜头；主光聚脸、四周压暗 |
| 末段 | medium close-up, camera pulling back slowly | 唱完最后一句、尾音拉长、回望镜头后低头定格；光渐暗只剩轮廓光 |

想**完全照抄**工作流那条固定句（全片不换镜头，最保守，适合口播/说话视频）：

```
--prompt-style fixed
```

想用中文四要素版：`--prompt-lang zh`（景别 + 动作 + 光 + 环境 + 一致性锚点）。

改法：`mv.json` 里 `segments[].prompt` 随便改，空着的才会被 `prompts --mode auto` 补；
想整片重刷就加 `--force`。**逐段手改的收益远大于堆形容词**——尤其是「同一个人」这件事。

## 中文镜头库（`--prompt-lang zh`，可选）

脚本内置 8 条中文镜头（`SHOT_LIBRARY_ZH`）+ 一句一致性锚点
「人物、服装、妆容、肤色与纹路与参考图保持一致，完整头部在画内，一个连续镜头不切换」，
段序与英文版一一对应。适合需要中文语感、或想让中文模型续写提示词的场合。

## 四要素模板（中文，60–160 字）

```
[景别+机位] + [人物在做什么（演唱动作/情绪）] + [光影变化] + [环境/氛围]
```

范例：

> 正面中景，镜头缓慢推近。图中的女人低声开口唱歌，肩膀随节拍轻轻起伏，发丝被风带起。
> 仓库高窗的斜阳从左侧扫过她的脸，霓虹纹路随呼吸明暗流动。浅景深，背景虚化的水泥柱缓慢平移。

> 侧面近景，镜头绕着人物半圈。她仰头唱高音，脖颈线条绷起，一只手抬到胸前。
> 冷蓝追光从背后打亮轮廓，暖橙补光在下巴投出阴影。空气里有细尘浮动。

> 全身全景，固定机位，人物在场地中央边唱边缓慢转身。地面反射霓虹条纹，
> 顶灯随鼓点一格格切换颜色。画面留出上方空间。

## 10 秒的表演节奏（写的时候按这个分拍）

| 时间 | 该发生什么 | 提示词里怎么写 |
|---|---|---|
| 0–3s | 建立：眼神落定、开口 | 「抬眼看着镜头开口唱」 |
| 3–7s | 动作：走位 / 转身 / 抬手 / 靠近镜头 | 「向前一步靠近镜头，抬手拨开头发」 |
| 7–10s | 收：定格、闭眼、回望、尾音拉长 | 「尾音拉长，微微闭眼后回望镜头」 |

## 段与段的连续性

- **别每段都写同一句**。全段复制「图中的女人正在唱歌」→ 模型退化成几乎静止的唱歌镜头，剪起来像卡住。
- 换景别不换人：段 1 特写、段 2 中景、段 3 侧面近景、段 4 全景、段 5 推近特写、段 6 收尾定格。
- 换光不换装：服装/场景以定妆图为事实。写「换一套红裙」「场景换成海边」会和参考图打架，出现跳变。
- 尾巴段（借窗的那段）通常是副歌最后一句：给它一个明确的收束（定格/闭眼/转身离场）。

## 一支 60 秒歌的常用六段编排

| 段 | 景别 | 表演节拍 | 光 |
|---|---|---|---|
| 1 | 正面中景 | 开口、眼神落定 | 侧窗自然光，柔和 |
| 2 | 中景推近 | 向前一步、抬手 | 主光变亮，色温偏暖 |
| 3 | 侧面近景 | 仰头唱、脖颈线条 | 背后轮廓光+冷蓝 |
| 4 | 全身全景 | 场地中央边唱边转身 | 地面反射霓虹，顶灯变色 |
| 5 | 特写 | 闭眼、气声、发丝遮脸 | 单侧硬光，高对比 |
| 6 | 中景固定 | 尾音、回望、定格 | 光渐暗收尾 |

## 英文六段式（要更精确的控制时用）

H3 Ref2VA 官方格式是六段：`subject_definitions` / `summary` / `retention_analysis` /
`detailed_description` / `overall_soundscape` / `non_diegetic_music`，参考标签用 `<Picture 1>` 指定妆图。
本机已装 `h3-prompt-writing` 技能，它的 `references/ref-en.txt` 是完整规范。
10 秒 MV 段用简版即可：

```text
subject_definitions:
<Subject 1> is the woman in <Picture 1>, same outfit, same body paint, same warehouse space.
summary:
A 10-second continuous singing shot of <Subject 1>, ref2va, lip movement driven by the supplied audio.
retention_analysis:
<Subject 1> is fully preserved: face, hair, outfit and body paint unchanged.
detailed_description:
[Shot 1] Medium close-up, camera slowly pushes in. She opens her mouth and sings, shoulders rising with the beat...
overall_soundscape:
Quiet warehouse room tone, faint wind through broken windows.
non_diegetic_music:
None — the supplied vocal track is the only music.
```

注意：**歌词/台词原文照抄，别翻译**；`non_diegetic_music` 写 `None`，因为成片音轨就是原曲。

## 让模型自己写：`prompts --mode qwen`

原工作流自带的 Qwen3.5-VL 9B 会「看着定妆图」写提示词。脚本给它的输入是**导演意图**（不是裸提示词），
形如：

```
看图后写一条 MiniMax H3 Ref2VA 的中文视频提示词，用于数字人演唱 MV 的一段。
本段是第 3/18 段，时长 10 秒。
表演意图：侧面近景，镜头绕人物移动约四分之一圈；仰头唱到高音…；背后冷色追光…；逆光里有细尘…
要求：不换服装、不换场景、不出现第二个主体；一个连续镜头，不要切镜；
不写字幕、不写歌词文字、不提口型和嘴型；60-160 字，直接给出提示词正文。
```

`skill加载器` 里注入了本机的 `h3-prompt-writing` 技能，所以输出天然靠向 H3 Ref2VA 的六段式语感。
生成结果写回 `segments[].prompt`，`prompt_source = qwen`；某段失败会用镜头库补那一段，不会中断整片。

用法顺序（重要）：**先把全片提示词写完，再开渲染**。`oneshot --prompt-mode qwen` 已经替你按这个顺序做；
手动模式就是 `prompts --mode qwen` 然后 `run`。这样 9B 的显存占用与 H3 的渲染不会互相踩。

写完一定抽查两段：Qwen 有时会把「图中」写成第三人称叙事，或把歌词当台词写进去——手改两句比重新生成便宜。

## 实测经验（本机 2 段试跑得到的）

- **关键配饰/服装元素要点名**。参考图里人物戴草帽，第 1 段（提示词没提配饰）草帽直接丢了，
  第 2 段（提示词提到"抬眼看着镜头"、镜头抬高了构图）草帽又回来了 → 同一人前后不一致。
  修法：每段都顺手写一句「戴着草帽」/「穿着米色吊带」这类**不变的锚点**；或换一张配饰清晰完整的参考图。
- **构图别切头**。4:3、1MP 时模型爱把头顶切出去。要完整头部就写「完整头部在画内，头顶留一点空间」，
  或在参考图里本来就留出头顶余量。
- **同段重跑换 seed 就换表演**。表演不满意时先改 seed（`segments[].seed`），改提示词的收益更慢。

## 反例（这些写法会翻车）


| 写法 | 后果 |
|---|---|
| 「对口型演唱，嘴型必须准确」 | 模型分心去画嘴，脸部变形 |
| 每段都「图中的女人正在唱歌」 | 全片几乎静止，剪起来像卡住 |
| 「换一身红裙 / 场景换成海边」 | 与定妆图冲突，出现服装闪烁、背景跳变 |
| 「画面出现歌词字幕」 | 生成乱码文字，后期还得擦 |
| 一段写四五个镜头切换 | H3 单段只吃一个连续镜头，硬塞会糊成跳切 |
| 写「电影感、唯美、大片」 | 无信息量，效果等于没写；换成具体的机位/光位/色温 |

## 交付前自检

- [ ] 每段都有独立 prompt，且景别/光在不同段之间有变化
- [ ] 没有一段写换装、换场景、字幕、多人
- [ ] 尾段（`out_t` 最短那段）有收束动作
- [ ] 竖屏（`9:16 (Portrait)`）时构图偏"中景以上"，给歌词字幕留位置
