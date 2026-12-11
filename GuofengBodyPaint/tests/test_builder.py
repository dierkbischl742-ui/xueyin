# -*- coding: utf-8 -*-
"""离线单测：不启动 ComfyUI，直接验证 schema / 数据 / 提示词构建。

用法：py -3.12 tests/test_builder.py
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

FAIL = []


def check(cond, msg):
    if cond:
        print("  ok   %s" % msg)
    else:
        print("  FAIL %s" % msg)
        FAIL.append(msg)


def defaults():
    vals = {}
    for field, catalog in D.CATALOGS.items():
        vals[field] = D.UNSET
    vals.update({
        "载体": "人体国画",
        "部位": "背部",
        "国风题材": D.UNSET,
        "道教图式": D.UNSET,
        "主色": "青花蓝",
        "技法": "细笔勾线",
        "构图": "脊柱中轴对称",
        "光线": "柔和散射光",
        "镜头": "85mm f/8",
        "色温": "中性4500-5000K",
        "机位": "半身背视",
        "留白": "留白40%",
        "金饰": "金仅走线",
        "文字": "不生成文字",
        "人物": "东方面孔的成年模特",
        "笔画气质": "女子纤细笔调",
        "合规确认": "已确认成年授权",
        "模板": D.CUSTOM,
        "种子": 7,
    })
    return vals


print("[1] 数据完整性")
for catalog_name, catalog in D.CATALOGS.items():
    zh = [o["zh"] for o in catalog]
    check(len(zh) == len(set(zh)), "%s 标签不重复 (%d)" % (catalog_name, len(zh)))
    check(all(o["prompt"].strip() for o in catalog), "%s 每条都有英文提示词" % catalog_name)

print("[2] 预设字段名合法")
for name, p in D.PRESETS.items():
    unknown = [k for k in p if not k.startswith("_")
               and k not in D.CATALOGS]
    check(not unknown, "%s 预设字段都在 CATALOGS 内 %s" % (name, unknown or ""))

print("[3] 预设标签存在")
for name, p in D.PRESETS.items():
    bad = []
    for field, label in p.items():
        if field.startswith("_"):
            continue
        if label == D.UNSET:  # 预设可以显式「不指定」，把字段让空
            continue
        if label not in [o["zh"] for o in D.CATALOGS[field]]:
            bad.append((field, label))
    check(not bad, "%s 标签都存在 %s" % (name, bad or ""))

print("[4] 构建输出")
pos, frag, neg, info = B.generate(defaults())
check(pos.startswith("Chinese ink painting"), "正向以载体开头")
check("adult model" in pos, "强制 adult 描述")
check(len(frag) > 30, "纹样片段有长度 %d" % len(frag))
missing = [c.strip() for c in frag.split(",") if c.strip() and c.strip() not in pos]
check(not missing, "纹样片段每一段都在正向里 %s" % (missing[:2] or ""))
check("neon colors" in neg, "负向含基础反向标签")
check("【中国风人体彩绘】" in info, "参数说明有标题")
check("合规：已确认" in info, "合规行存在")

print("[5] 每个预设都能构建且不崩")
for name in D.PRESETS:
    v = defaults()
    v["模板"] = name
    pos, frag, neg, info = B.generate(v)
    check(len(pos) > 60, "%s 正向长度 %d" % (name, len(pos)))
    check(len(info) > 40, "%s 参数说明长度 %d" % (name, len(info)))

print("[6] 预设被手动选择覆盖")
v = defaults()
v["模板"] = "青花龙纹躯干"
v["主色"] = "朱砂红"
pos, frag, neg, info = B.generate(v)
check("cinnabar" in pos, "手动主色覆盖预设的石青")
check("cobalt blue-and-white dragon" in pos, "预设的青花龙纹仍在")

print("[7] 随机与种子可复现")
v = defaults()
v["模板"] = "满背朝元图式"
v["国风题材"] = D.RANDOM
v["道教图式"] = D.RANDOM
a = B.generate(v)[0]
b = B.generate(v)[0]
check(a == b, "同种子同结果")
v2 = dict(v, 种子=999)
check(B.generate(v2)[0] != a, "换种子结果变化")

print("[8] 未知标签不崩")
v = defaults()
v["主色"] = "不存在的颜色"
pos, frag, neg, info = B.generate(v)
check("不存在的颜色" not in pos, "未知标签不写进提示词")

print("[9] 未确认合规要告警")
v = defaults()
v["合规确认"] = "未确认"
info = B.generate(v)[3]
check("⚠ 合规" in info, "未确认合规有告警")

print("[10] 示例工作流与 schema 对齐")
_spec = importlib.util.spec_from_file_location(
    "guofeng_node", os.path.join(ROOT, "__init__.py"))
NODE = importlib.util.module_from_spec(_spec)
sys.modules["guofeng_node"] = NODE
_spec.loader.exec_module(NODE)
schema = NODE._schema()
wf_path = os.path.join(ROOT, "workflows", "示例_国风人体彩绘.json")
if os.path.isfile(wf_path):
    with open(wf_path, encoding="utf-8") as f:
        wf = json.load(f)
    node = [n for n in wf["nodes"] if n["type"] == "GuofengBodyPaint"][0]
    check(len(node["widgets_values"]) == len(schema),
          "widgets 数量 %d == schema %d" % (len(node["widgets_values"]), len(schema)))
    check(len(node["outputs"]) == 4, "输出 4 路")
else:
    check(False, "示例工作流存在")

print("[11] 预设能压过默认值（用户没动过的字段）")
v = dict(B.DEFAULT_SELECTION)
v["模板"] = "面部花钿太极"
pos, frag, neg, info = B.generate(v)
check("部位：未指定" in info, "面部预设不再绑显式部位，交给载体与补充描述")
check("局部特写" in info, "预设的机位生效")
v2 = dict(v, 部位="肩部")
pos2, _, _, info2 = B.generate(v2)
check("部位：肩部" in info2, "用户改过的字段仍然优先")

print("[12] 所有标签都带「随机」")
missing = []
for name, (kind, opts) in schema.items():
    if not isinstance(kind, list) or name == "模板":
        continue
    if name in NODE.NO_RANDOM_FIELDS:
        continue
    if D.RANDOM not in kind:
        missing.append(name)
    if opts.get("default") not in kind:
        missing.append(name + "(默认值不在选项内)")
check(not missing, "每个下拉都含随机且默认值合法 %s" % (missing[:3] or ""))
check(D.RANDOM not in schema["合规确认"][0], "合规确认是安全项，不参与随机")
check("不指定" not in schema["合规确认"][0], "合规确认不给「不指定」")

print("[13] 随机会真的换标签，且种子可复现")
v = dict(B.DEFAULT_SELECTION)
for f in ("载体", "人物", "笔画气质", "部位", "主色", "技法", "光线", "留白", "金饰", "文字"):
    v[f] = D.RANDOM
outs = set()
for seed in (1, 2, 3, 4, 5):
    outs.add(B.generate(dict(v, 种子=seed))[0])
check(len(outs) >= 3, "不同种子给出不同组合（%d/5 唯一）" % len(outs))
check(B.generate(dict(v, 种子=42))[0] == B.generate(dict(v, 种子=42))[0], "同种子完全一致")

print("[14] 前端面板文件齐全")
for rel in ("web/panel.js", "web/panel.css", "web/panel_spec.js", "routes.py"):
    check(os.path.isfile(os.path.join(ROOT, rel)), rel + " 存在")
spec_path = os.path.join(ROOT, "web", "panel_spec.js")
if os.path.isfile(spec_path):
    raw = open(spec_path, encoding="utf-8").read()
    check('"node": "GuofengBodyPaint"' in raw, "panel_spec 指向本节点")
    body = raw.split("export const SPEC = ", 1)[1].split("\n\nexport default")[0].rstrip().rstrip(";")
    spec = json.loads(body)
    ui_fields = [f["name"] for g in spec["groups"] for f in g["fields"]]
    check(set(ui_fields) == set(schema) - {"模板"},
          "面板字段与 schema 一致 (%d)" % len(ui_fields))
    combos = [f for g in spec["groups"] for f in g["fields"] if f["type"] == "combo"]
    random_ok = [f["name"] for f in combos
                 if f["name"] not in NODE.NO_RANDOM_FIELDS and D.RANDOM not in f["options"]]
    check(not random_ok, "面板下拉也都带随机 %s" % (random_ok or ""))

print()
if FAIL:
    print("FAILED %d 项" % len(FAIL))
    sys.exit(1)
print("ALL PASS")
