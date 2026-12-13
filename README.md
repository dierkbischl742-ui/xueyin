# 雪垠 · ComfyUI 节点合集（xueyin）

人体彩绘题材的 ComfyUI 自定义节点，纯标准库实现、无第三方依赖，输出可直接接 `CLIPTextEncode` 的正 / 负向提示词。

| 节点 | 独立仓库（推荐用它安装） | 类名 | 分类 | 注册表 ID |
| --- | --- | --- | --- | --- |
| 人体彩绘 · Studio | [ComfyUI-BodyPaintStudio](https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio) | `BodyPaintStudio` | `提示词/人体彩绘` | `comfyui-bodypaintstudio` |
| 中国风人体彩绘 † | [ComfyUI-GuofengBodyPaint](https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint) | `GuofengBodyPaint` | `提示词/中国风人体彩绘` | `comfyui-guofeng-bodypaint` |
| 国风人体彩绘 · Studio | [ComfyUI-GuofengBodyPaintStudio](https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaintStudio) | `GuofengBodyPaintStudio` | `提示词/国风人体彩绘` | 待发布 |

† 该节点的子目录已从合集移出，独立仓库与注册表包仍然可用。

> 本仓库是**源码合集**：节点放在 `BodyPaintStudio/`、`GuofengBodyPaint/`、`GuofengBodyPaintStudio/` 子目录，内容与上面的独立仓库一致。
> 要装进 ComfyUI，请用独立仓库（根目录即包），或把子目录手动拷进 `custom_nodes/`——ComfyUI 不会加载包内子目录的 `__init__.py`。

---

## 一、安装

### 方式 A：ComfyUI-Manager「Install via Git URL」（推荐）

在 Manager 的安装对话框里填其中一个地址，装完重启 ComfyUI：

```
https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio.git
https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint.git
https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaintStudio.git
```

### 方式 B：手动 git clone

```powershell
cd "<ComfyUI路径>\custom_nodes"
git clone https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio.git
git clone https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint.git
git clone https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaintStudio.git
```

### 方式 C：从本合集里拷子目录

```powershell
git clone https://github.com/dierkbischl742-ui/xueyin.git
Copy-Item .\xueyin\BodyPaintStudio       "<ComfyUI路径>\custom_nodes\ComfyUI-BodyPaintStudio"       -Recurse
Copy-Item .\xueyin\GuofengBodyPaint      "<ComfyUI路径>\custom_nodes\ComfyUI-GuofengBodyPaint"      -Recurse
Copy-Item .\xueyin\GuofengBodyPaintStudio "<ComfyUI路径>\custom_nodes\ComfyUI-GuofengBodyPaintStudio" -Recurse
```

装好后重启 ComfyUI，画布双击搜索 **人体彩绘 · Studio** / **中国风人体彩绘** / **国风人体彩绘 · Studio**。
示例工作流用 `工作流 → 打开` 载入各自 `workflows/` 下的 json（文件名均为 ASCII：`example_*.json`）。

不想开 ComfyUI 也能看界面：双击节点目录里的 `tools/preview.html`（国风节点加 `?random` 可看随机态；Studio 类面板可用 `preview_full.html`）。

### 关于 Manager 的「搜索安装」

Manager 的搜索走 ComfyUI 官方注册表 registry.comfy.org，**只有已发布且审核通过的包能被搜到**：

- `comfyui-bodypaintstudio`、`comfyui-guofeng-bodypaint` 已发布（Publisher `xueyin`），1.0.1 已审核通过、可按 ID 安装；更新的版本审核中
- `comfyui-guofengbodypaintstudio`（国风人体彩绘 · Studio）尚未发布到注册表，搜索会是「未找到」，请用 Git URL 安装

---

## 二、目录结构

```
xueyin/
├── BodyPaintStudio/                  # = dierkbischl742-ui/ComfyUI-BodyPaintStudio
│   ├── __init__.py builder.py paint_data.py studio_spec.py pyproject.toml README.md .gitignore
│   ├── tests/ tools/ web/ workflows/example_bodypaint.json
├── GuofengBodyPaint/                 # = dierkbischl742-ui/ComfyUI-GuofengBodyPaint
│   ├── __init__.py builder.py guofeng_data.py routes.py pyproject.toml README.md LICENSE .gitignore
│   ├── docs/ tests/ tools/ web/ workflows/example_guofeng_bodypaint.json
└── GuofengBodyPaintStudio/           # = dierkbischl742-ui/ComfyUI-GuofengBodyPaintStudio
    ├── __init__.py builder.py guofeng_studio_data.py guofeng_studio_spec.py pyproject.toml README.md LICENSE .gitignore
    ├── docs/（标签库 / 示例输出 / 面板预览） tests/ tools/ web/ workflows/example_guofeng_studio.json
```

---

## 三、三个节点的分工

- **BodyPaintStudio**（67 个控件）：主题风格 / 人物 / 装扮 / 动作场景 / 16 个部位彩绘风格 / 其他参数，偏向「现代人体彩绘写真」的整体出片控制。
- **GuofengBodyPaint**（25 个控件）：先定部位（背部整幅 / 肩胛 / 手臂 / 腰腹肋侧 / 面部…），再选国风题材与道教图式（太极、八卦、四象、暗八仙、朝元图式…），带 7 个一键模板；除安全项外所有标签可切「随机」。
- **GuofengBodyPaintStudio**（106 个控件）：把 Studio 的四列分区面板做成国风版——部位 × 40 种国风纹样先行，再叠国风流派、妆发、装扮身段、国风场景、氛围感觉、构图打光；情趣场景单独成特选档。

三者都是四路输出：正向提示词 / 彩绘片段 / 负向提示词 / 参数说明。细节见各自子目录的 `README.md`。

---

## 四、离线测试与产物生成

```powershell
# 在对应子目录内执行
python tools/gen_web_spec.py          # 重新生成 web/*_spec.js（产物，勿手改）
python tools/make_demo_workflow.py    # 重新生成 workflows/ 示例

python tests/test_studio.py           # BodyPaintStudio：138 项断言
python tests/test_makeup.py           # BodyPaintStudio：13 项断言
python tests/test_builder.py          # GuofengBodyPaint：14 组断言
python tests/test_studio.py           # GuofengBodyPaintStudio：14 项断言
```

---

## 五、许可

三个节点均为 MIT 授权（各自目录内附 `LICENSE` 或随仓库根授权）。

---

## 六、附：技能包（不是节点）

### comfyui-mv-maker —— 一键 MV 制作

- 仓库：https://github.com/dierkbischl742-ui/comfyui-mv-maker
- 本合集内路径：`comfyui-mv-maker/`
- 内容：`SKILL.md`（技能定义）+ `scripts/mv_build.py`（切段/提交/轮询/拼接，81KB）+ `scripts/mv_audio.py`（人声分离与音轨合并）+ 7 支实测 MV 工作流（`mv_*.json`）+ `assets/` 模板与词典 + `references/` 四份文档
- 管线：MiniMax H3 Ref2VA + SelfLift Avatar 两段式采样，每段帧数 17n+5（默认 243 帧 = 10.125s，24fps），自动切窗、断点续跑、末段补静音、成片合回整首歌
- 用法（技能加载后）：
  ```powershell
  python -u mv_build.py oneshot --song 歌.mp3 --image 定妆.png --name 我的MV --out "G:\我的MV"
  ```
- 注意：它不是 ComfyUI 自定义节点，没有 `__init__.py` / `NODE_CLASS_MAPPINGS`，**不能**放进 `custom_nodes/`，也不发布到 Registry；它是给 Agent 用的技能包（`SKILL.md` + 脚本 + 工作流资产）。
