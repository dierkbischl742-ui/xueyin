# 雪垠 · ComfyUI 节点合集（xueyin）

人体彩绘题材的两个 ComfyUI 自定义节点，纯标准库实现、无第三方依赖，输出可直接接 `CLIPTextEncode` 的正 / 负向提示词。

| 子目录 | 节点显示名 | 类名 | 分类 |
| --- | --- | --- | --- |
| `BodyPaintStudio/` | 人体彩绘 · Studio | `BodyPaintStudio` | `提示词/人体彩绘` |
| `GuofengBodyPaint/` | 中国风人体彩绘 | `GuofengBodyPaint` | `提示词/中国风人体彩绘` |

---

## 一、目录结构

```
xueyin/
├── BodyPaintStudio/                 # 节点一：人体彩绘 · Studio
│   ├── __init__.py                  # 节点定义（分组面板控件）+ NODE_CLASS_MAPPINGS
│   ├── builder.py                   # 提示词组装（纯函数，可离线单测）
│   ├── paint_data.py                # 彩绘标签库
│   ├── studio_spec.py               # 面板分区 spec（唯一数据源）
│   ├── web/                         # 前端面板：bodypaint_studio.js / panel_dom.js / studio_spec.js / panel.css
│   ├── tools/                       # gen_web_spec.py / make_demo_workflow.py / preview.html
│   ├── tests/                       # test_studio.py / test_makeup.py
│   ├── workflows/示例_人体彩绘.json
│   ├── pyproject.toml · README.md
│   └── （无 LICENSE，随仓库根授权）
└── GuofengBodyPaint/                # 节点二：中国风人体彩绘
    ├── __init__.py                  # 25 个控件 + 默认值 + tooltip，注册 /guofeng_bodypaint/compose
    ├── builder.py                   # 提示词组装（纯函数）
    ├── guofeng_data.py              # 国风 / 道教图式标签库
    ├── routes.py                    # 面板实时预览接口
    ├── web/                         # panel.js / panel.css / panel_spec.js
    ├── docs/                        # 标签库文档 + 面板预览图
    ├── tools/                       # gen_web_spec.py / make_demo_workflow.py / make_preview_html.py / preview.html
    ├── tests/test_builder.py
    ├── workflows/示例_国风人体彩绘.json
    ├── LICENSE · pyproject.toml · README.md
    └── _oneoff_parts4.py            # 一次性数据整理脚本（不参与运行）
```

> ComfyUI 不加载包内子目录的 `__init__.py`。本仓库是**合集**，安装时必须把对应子目录整个拷进 `custom_nodes/`，见下节。

---

## 二、安装

```powershell
git clone https://github.com/dierkbischl742-ui/xueyin.git
# 二选一（或都装）
Copy-Item .\xueyin\BodyPaintStudio    "<ComfyUI路径>\custom_nodes\" -Recurse
Copy-Item .\xueyin\GuofengBodyPaint   "<ComfyUI路径>\custom_nodes\" -Recurse
```

装好后重启 ComfyUI，画布双击搜索 **人体彩绘 · Studio** / **中国风人体彩绘**。
示例工作流用 `工作流 → 打开` 载入各自 `workflows/` 下的 json。

不想开 ComfyUI 也能看界面：双击子目录里的 `tools/preview.html`（国风节点加 `?random` 可看随机态）。

---

## 三、两个节点的分工

- **BodyPaintStudio**：主题风格 / 人物 / 装扮 / 动作场景 / 16 个部位彩绘风格 / 其他参数，偏向「现代人体彩绘写真」的整体出片控制，四路输出（正向 / 彩绘片段 / 负向 / 参数说明）。
- **GuofengBodyPaint**：先定部位（背部整幅 / 肩胛 / 手臂 / 腰腹肋侧 / 面部…），再选国风题材与道教图式（太极、八卦、四象、暗八仙、朝元图式…），带配色技法、摄影打光、留白与合规确认、7 个一键模板；除安全项外所有标签可切「随机」。

各自细节见子目录内的 `README.md`。

---

## 四、离线测试与产物生成

```powershell
# 默认面板 spec / 示例工作流 / 预览页（在对应子目录内执行）
python tools/gen_web_spec.py
python tools/make_demo_workflow.py

# 离线单测
python -m pytest tests -q          # 或 python tests/test_builder.py
```

`web/*_spec.js` 由 `tools/gen_web_spec.py` 生成的产物，**不要手改**。

---

## 五、许可

`GuofengBodyPaint/LICENSE` 为 MIT；两个节点均为 MIT 授权。
