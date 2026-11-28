# -*- coding: utf-8 -*-
"""ComfyUI-BodyPaintStudio

人体彩绘（body painting）提示词节点：一组带主题分区的自定义面板 UI，
输出可直接接 CLIPTextEncode 的正向 / 负向提示词。

面板结构来自 studio_spec.SECTIONS，前端脚本在 web/js/bodypaint_studio.js。
"""

import os

try:
    from . import studio_spec as S
    from .builder import generate as build_prompt
except ImportError:  # pragma: no cover - 允许脱离包上下文 import
    import studio_spec as S
    from builder import generate as build_prompt

NODE_NAME = "BodyPaintStudio"
DISPLAY_NAME = "人体彩绘 · Studio"
CATEGORY = "提示词/人体彩绘"
DESCRIPTION = (
    "人体彩绘一站式节点：主题风格 / 人物 / 装扮 / 动作场景 / 16 个部位的彩绘种类 / 其他参数。"
    "输出正向、彩绘片段、负向与参数说明。"
)


class BodyPaintStudio:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": S.widget_schema()}

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("正向提示词", "彩绘片段", "负向提示词", "参数说明")
    FUNCTION = "generate"
    CATEGORY = CATEGORY
    DESCRIPTION = DESCRIPTION
    OUTPUT_NODE = False

    def generate(self, **kwargs):
        positive, paint_fragment, negative, info = build_prompt(kwargs)
        return (positive, paint_fragment, negative, info)


NODE_CLASS_MAPPINGS = {NODE_NAME: BodyPaintStudio}
NODE_DISPLAY_NAME_MAPPINGS = {NODE_NAME: DISPLAY_NAME}

WEB_DIRECTORY = "./web"
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]


def _register_package_web():
    """ComfyUI 会用 WEB_DIRECTORY 自动挂载；这里只保证路径存在。"""
    return os.path.isdir(os.path.join(os.path.dirname(__file__), "web"))