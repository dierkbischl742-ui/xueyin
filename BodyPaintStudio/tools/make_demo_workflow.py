# -*- coding: utf-8 -*-
"""生成一份含本节点的最小 UI 格式工作流，方便直接拖进 ComfyUI / 手动核对面板。

    python tools/make_demo_workflow.py [输出路径]
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import studio_spec as S  # noqa: E402

OUTPUTS = [
    ("正向提示词", "STRING"),
    ("彩绘片段", "STRING"),
    ("负向提示词", "STRING"),
    ("参数说明", "STRING"),
]


def widget_values():
    """按控件顺序生成 widgets_values；seed 后面紧跟 control_after_generate。"""
    values = S.defaults()
    out = []
    for name in S.FIELDS:
        out.append(values[name])
        if name == "seed":
            out.append("randomize")
    return out


def build():
    node = {
        "id": 1,
        "type": "BodyPaintStudio",
        "pos": [80, 80],
        "size": [470, 900],
        "flags": {},
        "order": 0,
        "mode": 0,
        "inputs": [],
        "outputs": [
            {"name": name, "type": kind, "links": [], "slot_index": index}
            for index, (name, kind) in enumerate(OUTPUTS)
        ],
        "title": "人体彩绘 · Studio",
        "properties": {"Node name for S&R": "BodyPaintStudio"},
        "widgets_values": widget_values(),
        "color": "#382a52",
        "bgcolor": "#1a1327",
    }
    return {
        "last_node_id": 1,
        "last_link_id": 0,
        "nodes": [node],
        "links": [],
        "groups": [],
        "config": {},
        "extra": {"ds": {"scale": 1, "offset": [0, 0]}},
        "version": 0.4,
    }


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "workflows", "example_bodypaint.json")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(build(), fh, ensure_ascii=False, indent=2)
    print("wrote %s" % target)


if __name__ == "__main__":
    main()