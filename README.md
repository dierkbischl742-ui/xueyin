# 雪垠 · ComfyUI 节点合集（xueyin）

人体彩绘题材的两个 ComfyUI 自定义节点，纯标准库实现、无第三方依赖，输出可直接接 `CLIPTextEncode` 的正 / 负向提示词。

| 节点 | 独立仓库（推荐用它安装） | 类名 | 分类 |
| --- | --- | --- | --- |
| 人体彩绘 · Studio | [ComfyUI-BodyPaintStudio](https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio) | `BodyPaintStudio` | `提示词/人体彩绘` |
| 中国风人体彩绘 | [ComfyUI-GuofengBodyPaint](https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint) | `GuofengBodyPaint` | `提示词/中国风人体彩绘` |

> 本仓库是**源码合集**：两个节点分别放在 `BodyPaintStudio/`、`GuofengBodyPaint/` 子目录，内容与上面的独立仓库一致。
> 要装进 ComfyUI，请用独立仓库（根目录即包），或把子目录手动拷进 `custom_nodes/`——ComfyUI 不会加载包内子目录的 `__init__.py`。

---

## 一、安装

### 方式 A：ComfyUI-Manager「Install via Git URL」（推荐）

在 Manager 的安装对话框里填其中一个地址，装完重启 ComfyUI：

```
https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio.git
https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint.git
```

### 方式 B：手动 git clone

```powershell
cd "<ComfyUI路径>\custom_nodes"
git clone https://github.com/dierkbischl742-ui/ComfyUI-BodyPaintStudio.git
git clone https://github.com/dierkbischl742-ui/ComfyUI-GuofengBodyPaint.git
```

### 方式 C：从本合集里拷子目录

```powershell
git clone https://github.com/dierkbischl742-ui/xueyin.git
Copy-Item .\xueyin\BodyPaintStudio   "<ComfyUI路径>\custom_nodes\ComfyUI-BodyPaintStudio"  -Recurse
Copy-Item .\xueyin\GuofengBodyPaint  "<ComfyUI路径>\custom_nodes\ComfyUI-GuofengBodyPaint" -Recurse
```

装好后重启 ComfyUI，画布双击搜索 **人体彩绘 · Studio** / **中国风人体彩绘**。
示例工作流用 `工作流 → 打开` 载入各自 `workflows/` 下的 json。

不想开 ComfyUI 也能看界面：双击节点目录里的 `tools/preview.html`（国风节点加 `?random` 可看随机态）。

### 关于 Manager 的「搜索安装」

Manager 的搜索走 ComfyUI 官方注册表 registry.comfy.org，**只有已发布的包能被搜到**。
这两个包目前尚未发布到注册表，所以在搜索框里搜不到、只会提示「未找到」；请用上面的 Git URL 方式安装。
（发布到注册表后此处会更新为可直接搜索的 CNR ID。）

---

## 二、目录结构

```
xueyin/
├── BodyPaintStudio/                 # = dierkbischl742-ui/ComfyUI-BodyPaintStudio
│   ├── __init__.py builder.py paint_data.py studio_spec.py pyproject.toml README.md .gitignore
│   ├── tests/ tools/ web/ workflows/
└── GuofengBodyPaint/                # = dierkbischl742-ui/ComfyUI-GuofengBodyPaint
    ├── __init__.py builder.py guofeng_data.py routes.py pyproject.toml README.md LICENSE .gitignore
    ├── docs/ tests/ tools/ web/ workflows/
```

---

## 三、两个节点的分工

- **BodyPaintStudio**：主题风格 / 人物 / 装扮 / 动作场景 / 16 个部位彩绘风格 / 其他参数，偏向「现代人体彩绘写真」的整体出片控制，四路输出（正向 / 彩绘片段 / 负向 / 参数说明）。
- **GuofengBodyPaint**：先定部位（背部整幅 / 肩胛 / 手臂 / 腰腹肋侧 / 面部…），再选国风题材与道教图式（太极、八卦、四象、暗八仙、朝元图式…），带配色技法、摄影打光、留白与合规确认、7 个一键模板；除安全项外所有标签可切「随机」。

各自细节见子目录内的 `README.md`。

---

## 四、离线测试与产物生成

```powershell
# 在对应子目录内执行
python tools/gen_web_spec.py          # 重新生成 web/*_spec.js（产物，勿手改）
python tools/make_demo_workflow.py    # 重新生成 workflows/ 示例
python tests/test_studio.py           # BodyPaintStudio：137 项断言
python tests/test_makeup.py           # BodyPaintStudio：13 项断言
python tests/test_builder.py          # GuofengBodyPaint：14 组断言
```

---

## 五、许可

两个节点均为 MIT 授权（`GuofengBodyPaint/LICENSE`）。
