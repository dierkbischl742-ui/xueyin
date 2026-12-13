# -*- coding: utf-8 -*-
"""ComfyUI-GuofengBodyPaintStudio —— 国风人体彩绘 · Studio

按「人体彩绘 · Studio」的四列分区面板做国风版：
    主题 · 风格 / 人物 / 装扮 / 动作 · 身段 / 国风 · 场景 / 氛围感觉 /
    情趣场景（特选）/ 彩绘种类 · BODY PAINT（16 部位）/ 国风题材 · 纹样 /
    构图 · 摄影 / 其他参数

输出四个字符串：正向提示词、彩绘片段、负向提示词、参数说明。
数据源：docs/国风人体彩绘标签库.md + Luori-Sunset 场景／氛围／情趣场景清单。
"""

import os

try:
    from . import guofeng_studio_spec as S
    from .builder import generate as build_prompt
except ImportError:  # pragma: no cover - 允许脱离包上下文 import（离线测试）
    import guofeng_studio_spec as S
    from builder import generate as build_prompt

NODE_NAME = "GuofengBodyPaintStudio"
DISPLAY_NAME = "国风人体彩绘 · Studio"
CATEGORY = "提示词/国风人体彩绘"
DESCRIPTION = (
    "国风人体彩绘一站式节点：部位 × 图案先行（16 个部位 × 40 种国风纹样），"
    "再叠国风流派、人物妆发、装扮身段、国风场景、氛围感觉与构图打光。"
    "场景与氛围感觉各自独立成组，情趣场景为单独的特选档。"
    "⚠️ NSFW / 18+：含「情趣场景（特选）」与「融合姿势」成人向分区，默认关闭；"
    "仅限成年人使用，模特须成年并授权，详见 docs/NSFW声明.md。"
)


class GuofengBodyPaintStudio:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": S.widget_schema()}

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("正向提示词", "彩绘片段", "负向提示词", "参数说明")
    FUNCTION = "compose"
    CATEGORY = CATEGORY
    DESCRIPTION = DESCRIPTION
    OUTPUT_NODE = False

    def compose(self, **kwargs):
        positive, bodypaint, negative, info = build_prompt(kwargs)
        return (positive, bodypaint, negative, info)


NODE_CLASS_MAPPINGS = {NODE_NAME: GuofengBodyPaintStudio}
NODE_DISPLAY_NAME_MAPPINGS = {NODE_NAME: DISPLAY_NAME}

WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]

# 打包遗漏前端目录时不至于整包 import 失败
_WEB_DIR = os.path.join(os.path.dirname(__file__), "web")
if not os.path.isdir(_WEB_DIR):  # pragma: no cover
    os.makedirs(_WEB_DIR, exist_ok=True)