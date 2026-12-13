# NSFW 声明 · NSFW Policy

> 适用于节点：**国风人体彩绘 · Studio**（类名 `GuofengBodyPaintStudio`）

## 1. 一句话

这是一个**成人向可选**的人体彩绘提示词节点：默认关闭成人向内容，开启后也只到「氛围向」为止，不做露骨描写。

## 2. 内容范围

- **本节点只输出文字提示词**，不生成、也不存储任何图像；最终画面由下游采样模型产生，责任在使用者。
- **默认配置不含露骨内容**：默认开启「艺术向保护」，负向词默认排除 `lingerie, bedroom setting, explicit nudity, spread legs, sexual act, provocative pose` 等。
- **明确不做**：性行为描写、生殖器 / 乳头特写、未成年相关的任何内容、真人换脸或非自愿题材。
- 人体彩绘题材本身包含**裸肤与裸露背部**等艺术性裸露，属人体绘画范畴，不等同于色情内容。

### 2.1 可选成人向档（本节点适用）

本节点有**可选**的成人向档「情趣场景」，默认**关闭**，且数据已隔离到独立模块 `adult_sensual_data.py`（开关关闭时不会被导入）。开启后只加入场景 / 氛围 / 光线 / 强度 / 道具这类氛围向描述，并追加「不露骨」负向词；不含性行为、生殖器或乳头特写描写。

## 3. 使用要求

1. **仅限 18 岁以上成年人**使用本节点，以及由它产出的提示词。
2. 出镜模特必须是**成年人**，并已签署**肖像使用与拍摄授权**。
3. 遵守你所在地区的法律、以及你发布平台的社区规则；公开发布请自行分级、打码或标注 NSFW。
4. **禁止**用于：未成年人相关、非自愿、偷拍、真人身份冒用或换脸、以及任何违法用途。

## 4. 合规与移除方式

- 成人向数据（若本节点有）隔离在独立文件 `adult_sensual_data.py`；**删除该文件**即可从包内彻底移除该档内容，其余功能不受影响。
- 节点上的「情趣开关」（若本节点有）默认 `关闭`，工作流里显式设为 `开启` 才会启用。
- 工作流可复现性不受影响：关闭状态下，成人向数据不会被导入，也就不会进入 `sys.modules`。

## 5. 许可与免责

本节点以 **MIT** 许可发布，按「现状」提供、不附带任何担保。作者与贡献者**不对使用者生成的内容及其后果承担责任**；使用者须自行确保合法、合规、已获授权。

---

## English summary

This is a **prompt-building node for adults only (18+)**. It emits **text prompts only** — it never generates images.
Default settings exclude explicit content (an "art guard" adds negative terms such as *explicit nudity, sexual act, lingerie, bedroom setting*).
An optional adult-oriented preset exists and is **off by default**, isolated in `adult_sensual_data.py`; when enabled it only adds mood/scene/lighting phrases plus a non-explicit negative prompt.
Explicit sexual acts, genital/nipple close-ups, minors, or non-consensual content are **out of scope and prohibited**.
Models depicted must be **adults with signed model/photo releases**. You are responsible for complying with local law and platform rules, and for adding your own NSFW tagging when publishing.
Licensed **MIT**, provided "as is", without warranty; authors accept no liability for outputs.
