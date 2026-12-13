# -*- coding: utf-8 -*-
"""ComfyUI · 中国风人体彩绘节点（GuofengBodyPaint）

下拉面板式提示词节点：载体定位 / 部位适配 / 国风题材 / 道教元素 / 配色技法 /
构图 / 摄影打光 / 留白与合规，输出可直接接 CLIPTextEncode 的正负向提示词。
前端面板见 web/（分组折叠 + 预设 chip + 实时预览）。
数据源：国风人体彩绘标签库（含道教元素）。
"""

import os

try:
    from . import guofeng_data as D
    from .builder import DEFAULT_SELECTION, generate as build_prompt
except ImportError:  # 允许脱离包上下文 import（离线测试）
    import guofeng_data as D
    from builder import DEFAULT_SELECTION, generate as build_prompt

NODE_NAME = "GuofengBodyPaint"
DISPLAY_NAME = "中国风人体彩绘"
CATEGORY = "提示词/中国风人体彩绘"
DESCRIPTION = (
    "中国风人体彩绘一站式提示词节点：先定部位（背部整幅/肩胛/手臂/腰腹肋侧/面部…），"
    "再选国风题材与道教图式（太极、八卦、四象、暗八仙、朝元图式…），"
    "每个标签都可切「随机」，配比留白与哑光金，自带摄影打光与反向标签。"
)

# 面板顺序：模板 chip 单独处理，其余按此顺序排列
WIDGET_ORDER = [
    "载体", "人物", "笔画气质", "部位",
    "国风题材", "道教图式", "瑞兽灵禽", "植物仙草", "暗八仙", "仙境典故", "衣冠纹样",
    "主色", "技法", "构图",
    "光线", "镜头", "色温", "机位",
    "留白", "金饰", "文字", "合规确认",
]

TOOLTIPS = {
    "模板": "一键预设；只覆盖你没改过的字段",
    "载体": "载体与定位：纸绢换成人皮之后的第一层区别",
    "部位A": "人体彩绘第一优先级：先定画在哪，再选图案",
    "部位B": "可叠加第二个部位",
    "道教图式": "卦爻与符文务必人工核对",
    "留白": "不上色的皮肤就是留白，建议 ≥40%",
    "金饰": "金只走线不铺面",
    "文字": "错字上身是这类题材最大的翻车点，建议不生成",
    "合规确认": "模特须成年并签署肖像与拍摄授权",
    "种子": "「随机」按此种子抽取，固定种子 = 可复现",
}

RANDOM_ALLOWED = True  # 所有标签都支持「随机」
NO_RANDOM_FIELDS = {"合规确认"}
NO_UNSET_FIELDS = {"合规确认"}  # 安全项必须明确选择，不给「不指定」


def _labels(catalog):
    return [o["zh"] for o in catalog]


def _d(key):
    return DEFAULT_SELECTION[key]


def _combo(field):
    """所有标签统一：[不指定, 随机] + 标签库。默认值必须落在选项中。"""
    options = []
    if field not in NO_UNSET_FIELDS:
        options.append(D.UNSET)
    if field not in NO_RANDOM_FIELDS and RANDOM_ALLOWED:
        options.append(D.RANDOM)
    options.extend(_labels(D.CATALOGS[field]))
    default = _d(field)
    if default not in options:
        options.insert(0, default)
    opts = {"default": default}
    tip = TOOLTIPS.get(field)
    if tip:
        opts["tooltip"] = tip
    return options, opts


def _schema():
    preset_labels = [D.CUSTOM] + [k for k in D.PRESETS if k != D.CUSTOM]
    schema = {"模板": (preset_labels, {"default": _d("模板"),
                                       "tooltip": TOOLTIPS["模板"]})}
    for field in WIDGET_ORDER:
        schema[field] = _combo(field)
    schema["附加描述"] = ("STRING", {"default": "", "multiline": True,
                                    "dynamicPrompts": False,
                                    "tooltip": "自己的补充描述，原样拼到提示词尾部（英文更稳）"})
    schema["种子"] = ("INT", {"default": int(_d("种子")), "min": 0, "max": 0xFFFFFFFF,
                              "tooltip": TOOLTIPS["种子"]})
    return schema


class GuofengBodyPaint:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": _schema()}

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("正向提示词", "纹样片段", "负向提示词", "参数说明")
    FUNCTION = "compose"
    CATEGORY = CATEGORY
    DESCRIPTION = DESCRIPTION
    OUTPUT_NODE = False

    def compose(self, **kwargs):
        positive, fragment, negative, info = build_prompt(kwargs)
        return (positive, fragment, negative, info)


NODE_CLASS_MAPPINGS = {NODE_NAME: GuofengBodyPaint}
NODE_DISPLAY_NAME_MAPPINGS = {NODE_NAME: DISPLAY_NAME}

WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]


def _register_routes():
    """给前端面板挂实时预览接口；非 ComfyUI 环境静默跳过。"""
    try:
        from . import routes
    except ImportError:
        try:
            import routes  # type: ignore
        except Exception:
            return False
    try:
        return routes.register()
    except Exception:
        return False


_register_routes()

# 保证前端目录存在（打包遗漏时不至于整包 import 失败）
_WEB_DIR = os.path.join(os.path.dirname(__file__), "web")
if not os.path.isdir(_WEB_DIR):  # pragma: no cover
    os.makedirs(_WEB_DIR, exist_ok=True)
