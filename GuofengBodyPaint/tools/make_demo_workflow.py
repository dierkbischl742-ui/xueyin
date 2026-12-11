# -*- coding: utf-8 -*-
"""生成示例工作流（UI 格式），widget 顺序直接取自节点 schema，永远不脱节。

用法：py -3.12 tools/make_demo_workflow.py
输出：workflows/示例_国风人体彩绘.json
"""

import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _load_node_module():
    spec = importlib.util.spec_from_file_location(
        "guofeng_node", os.path.join(ROOT, "__init__.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guofeng_node"] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load_node_module()

NODE_TYPE = P.NODE_NAME
TITLE = P.DISPLAY_NAME


def default_widgets():
    vals = []
    for name, (kind, opts) in P._schema().items():
        if isinstance(kind, list):
            vals.append(opts.get("default", kind[0]))
        elif kind == "STRING":
            vals.append(opts.get("default", ""))
        elif kind == "INT":
            vals.append(opts.get("default", 0))
        elif kind == "FLOAT":
            vals.append(opts.get("default", 0.0))
        elif kind == "BOOLEAN":
            vals.append(opts.get("default", False))
        else:
            raise ValueError(name)
    return vals


def build():
    note = (
        "中国风人体彩绘 · 用法\n"
        "1) 先选「部位A/B」——图案画在哪，比画什么更重要。\n"
        "2) 再选「国风题材 / 道教图式 / 瑞兽 / 暗八仙 / 仙境典故」。\n"
        "3) 「留白」保持 ≥40%：不上色的皮肤就是最高级的留白。\n"
        "4) 「金饰」只走线不铺面；「文字」建议不生成，题字交给真人书写或后期。\n"
        "5) 正向接 CLIPTextEncode，负向接同一个编码器的 negative。\n"
        "6) 卦爻、符箓、篆印务必人工核对；模特须成年并签署肖像授权。"
    )
    node = {
        "id": 1,
        "type": NODE_TYPE,
        "pos": [80, 80],
        "size": [470, 900],
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [],
        "outputs": [
            {"name": "正向提示词", "type": "STRING", "links": [], "slot_index": 0},
            {"name": "纹样片段", "type": "STRING", "links": [], "slot_index": 1},
            {"name": "负向提示词", "type": "STRING", "links": [], "slot_index": 2},
            {"name": "参数说明", "type": "STRING", "links": [], "slot_index": 3},
        ],
        "title": TITLE,
        "properties": {"Node name for S&R": NODE_TYPE},
        "widgets_values": default_widgets(),
        "color": "#3f2d1e",
        "bgcolor": "#1b1410",
    }
    note_node = {
        "id": 2,
        "type": "Note",
        "pos": [580, 80],
        "size": [400, 320],
        "flags": {},
        "order": 1,
        "mode": 0,
        "inputs": [],
        "outputs": [],
        "title": "用法",
        "properties": {"text": ""},
        "widgets_values": [note],
        "color": "#432",
        "bgcolor": "#653",
    }
    return {
        "last_node_id": 2,
        "last_link_id": 0,
        "nodes": [node, note_node],
        "links": [],
        "groups": [],
        "config": {},
        "extra": {"ds": {"scale": 1.0, "offset": [0, 0]}},
        "version": 0.4,
    }


if __name__ == "__main__":
    out_dir = os.path.join(ROOT, "workflows")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "示例_国风人体彩绘.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=False, indent=2)
    print("wrote", out, "widgets:", len(default_widgets()))
