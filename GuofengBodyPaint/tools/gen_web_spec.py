# -*- coding: utf-8 -*-
"""生成前端面板 spec（web/panel_spec.js），数据全部来自 Python 侧，保证前后端同一份标签库。

用法：py -3.12 tools/gen_web_spec.py
"""

import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


D = _load("guofeng_data", "guofeng_data.py")
B = _load("builder", "builder.py")

# 面板分组（顺序即界面顺序）
GROUPS = [
    ("方案", True, ["载体", "人物", "笔画气质"]),
    ("部位（先定画在哪）", True, ["部位"]),
    ("图案", True, ["国风题材", "道教图式", "瑞兽灵禽", "植物仙草",
                    "暗八仙", "仙境典故", "衣冠纹样"]),
    ("色彩 · 技法 · 构图", True, ["主色", "技法", "构图"]),
    ("摄影与打光", False, ["光线", "镜头", "色温", "机位"]),
    ("输出控制", False, ["留白", "金饰", "文字", "合规确认"]),
]

# 用 4 列磁贴矩阵呈现的字段（12 个身体部位正好 4 列 × 3 排）
GRID_FIELDS = {"部位"}

EXTRA_FIELDS = {
    "附加描述": {"type": "text", "label": "附加描述", "default": "",
                 "tooltip": "自己的补充句，原样拼到提示词尾部（英文更稳）"},
    "种子": {"type": "int", "label": "种子", "default": 0, "min": 0, "max": 4294967295,
             "tooltip": "「随机」按此种子抽取，固定种子=可复现"},
}

TOOLTIPS = {
    "模板": "一键预设；手动改过的字段不会被预设覆盖",
    "载体": "载体与定位：纸绢换成皮肤之后的第一层区别",
    "部位": "人体彩绘第一优先级：12 个部位，4 列 × 3 排，点一下就选",
    "国风题材": "",
    "道教图式": "卦爻/符文务必人工核对",
    "留白": "不上色的皮肤就是留白，建议 ≥40%",
    "金饰": "金只走线不铺面，闪粉克制",
    "文字": "错字上身是最大翻车点，建议不生成",
    "合规确认": "模特须成年并签署肖像与拍摄授权",
}


def field_spec(name):
    if name in EXTRA_FIELDS:
        item = dict(EXTRA_FIELDS[name])
        item["name"] = name
        return item
    catalog = D.CATALOGS[name]
    if name == "合规确认":  # 安全项：不给「不指定」「随机」
        options = [o["zh"] for o in catalog]
    elif name in GRID_FIELDS:
        # 12 个部位先排满 4 列 × 3 排，「随机 / 不指定」收在最后一排
        options = [o["zh"] for o in catalog] + [D.RANDOM, D.UNSET]
    else:
        options = [D.UNSET, D.RANDOM] + [o["zh"] for o in catalog]
    return {
        "name": name,
        "label": name,
        "type": "grid" if name in GRID_FIELDS else "combo",
        "options": options,
        "columns": 4,
        "default": B.DEFAULT_SELECTION[name],
        "tooltip": TOOLTIPS.get(name, ""),
        "notes": {o["zh"]: o["note"] for o in catalog if o.get("note")},
    }


def build():
    groups = []
    for name, is_open, fields in GROUPS:
        groups.append({"name": name, "open": is_open, "fields": [field_spec(f) for f in fields]})
    groups.append({"name": "补充", "open": False,
                   "fields": [field_spec("附加描述"), field_spec("种子")]})
    presets = []
    for pname, p in D.PRESETS.items():
        presets.append({
            "name": pname,
            "note": p.get("_note", ""),
            "fields": {k: v for k, v in p.items() if not k.startswith("_")},
        })
    return {
        "node": "GuofengBodyPaint",
        "title": "中国风人体彩绘",
        "randomValue": D.RANDOM,
        "unsetValue": D.UNSET,
        "groups": groups,
        "presets": presets,
        "defaults": dict(B.DEFAULT_SELECTION),
        "fieldOrder": ["模板"] + list(D.FIELD_ORDER) + ["合规确认", "附加描述", "种子"],
    }


def main():
    spec = build()
    out_dir = os.path.join(ROOT, "web")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "panel_spec.js")
    body = json.dumps(spec, ensure_ascii=False, indent=2)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("// 自动生成，请勿手改：py -3.12 tools/gen_web_spec.py\n")
        f.write("export const SPEC = ")
        f.write(body)
        f.write(";\n\nexport default SPEC;\n")
    print("wrote", out, "groups:", len(spec["groups"]),
          "fields:", sum(len(g["fields"]) for g in spec["groups"]))


if __name__ == "__main__":
    main()
