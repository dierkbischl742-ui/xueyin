# -*- coding: utf-8 -*-
"""中国风人体彩绘 —— 提示词构建（纯函数，可离线单测）

输入：节点 widgets 的 dict（中文键）
输出：(正向提示词, 纹样片段, 负向提示词, 参数说明)
"""

import random

try:
    from . import guofeng_data as D
except ImportError:  # 脱离包上下文（离线测试 / 直接运行）
    import guofeng_data as D

# 节点默认值 —— 唯一数据源：__init__.py 的 widget default 也读这里
DEFAULT_SELECTION = {
    "模板": D.CUSTOM,
    "载体": "人体国画",
    "人物": "东方面孔成年女性",
    "笔画气质": "女子纤细笔调",
    "部位": "背部",
    "国风题材": D.UNSET,
    "道教图式": D.UNSET,
    "瑞兽灵禽": D.UNSET,
    "植物仙草": D.UNSET,
    "暗八仙": D.UNSET,
    "仙境典故": D.UNSET,
    "衣冠纹样": D.UNSET,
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
    "合规确认": "已确认成年授权",
    "附加描述": "",
    "种子": 0,
}

TONE_LABELS = ("女子纤细笔调", "男子粗犷笔调", "中性笔调")


def _has_cjk(text):
    return any("\u4e00" <= ch <= "\u9fff" for ch in text or "")


def _entry(catalog_name, label):
    for item in D.CATALOGS.get(catalog_name, []):
        if item["zh"] == label:
            return item
    return None


def _subject(label):
    for item in D.SUBJECTS:
        if item["zh"] == label:
            return item
    return None


def _resolve(field, value, rng):
    """把下拉值解析成条目：处理「随机」「不指定」「不限」。"""
    if value in (None, "", D.UNSET, D.CUSTOM, "不限"):
        return None, value
    if value == D.RANDOM:
        pool = [o for o in D.CATALOGS.get(field, []) if o["zh"] not in (D.UNSET, D.CUSTOM)]
        if not pool:
            return None, D.UNSET
        pick = rng.choice(pool)
        return pick, pick["zh"]
    return _entry(field, value), value


def _clean(parts):
    out, seen = [], set()
    for p in parts:
        if not p:
            continue
        for chunk in str(p).split(","):
            t = chunk.strip()
            if not t:
                continue
            key = t.lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(t)
    return ", ".join(out)


def _merge_preset(values):
    """预设先铺底；只有用户「改过」的字段才覆盖预设。

    判定方式：字段值仍等于默认值就当没动过（预设优先），
    与默认值不同则视为用户显式选择（用户优先）。
    「随机」同样算显式选择。
    """
    preset_name = values.get("模板", D.CUSTOM) or D.CUSTOM
    merged, extra, note = {}, "", ""
    preset_fields = set()
    if preset_name != D.CUSTOM and preset_name in D.PRESETS:
        p = D.PRESETS[preset_name]
        for k, v in p.items():
            if not k.startswith("_"):
                merged[k] = v
                preset_fields.add(k)
        extra = p.get("_extra", "")
        note = p.get("_note", "")
    for field in D.FIELD_ORDER:
        v = values.get(field)
        if v in (None, "", D.UNSET, D.CUSTOM, "不限"):
            continue
        if field in preset_fields and v == DEFAULT_SELECTION.get(field):
            continue  # 没动过 → 预设优先
        merged[field] = v
    return preset_name, merged, extra, note


def generate(values):
    values = dict(DEFAULT_SELECTION, **(values or {}))
    seed = int(values.get("种子") or 0)
    rng = random.Random(seed)

    preset_name, merged, extra, preset_note = _merge_preset(values)

    chosen, prompts = {}, {}
    for field in D.FIELD_ORDER:
        item, label = _resolve(field, merged.get(field, D.UNSET), rng)
        chosen[field] = label
        if item:
            prompts[field] = item["prompt"]

    extra_text = (values.get("附加描述") or "").strip()

    # --- 纹样核心片段（可单独接在别的提示词后面） ---
    core = [
        prompts.get("载体"),
        prompts.get("部位"),
        prompts.get("国风题材"),
        prompts.get("道教图式"),
        prompts.get("瑞兽灵禽"),
        prompts.get("植物仙草"),
        prompts.get("暗八仙"),
        prompts.get("仙境典故"),
        prompts.get("衣冠纹样"),
        prompts.get("主色"),
        prompts.get("技法"),
    ]
    fragment = _clean(core)

    # --- 完整正向 ---
    full = [
        prompts.get("载体"),
        "adult model, painted directly on bare skin",
        prompts.get("人物"),
        prompts.get("笔画气质"),
        prompts.get("部位"),
        prompts.get("国风题材"),
        prompts.get("道教图式"),
        prompts.get("瑞兽灵禽"),
        prompts.get("植物仙草"),
        prompts.get("暗八仙"),
        prompts.get("仙境典故"),
        prompts.get("衣冠纹样"),
        prompts.get("主色"),
        prompts.get("技法"),
        prompts.get("构图"),
        prompts.get("留白"),
        prompts.get("金饰"),
        prompts.get("文字"),
        prompts.get("光线"),
        prompts.get("镜头"),
        prompts.get("色温"),
        prompts.get("机位"),
        extra,
        extra_text,
        D.QUALITY_TAIL,
    ]
    positive = _clean(full)

    # --- 负向 ---
    neg = [D.NEGATIVE_BASE]
    carrier_label = chosen.get("载体")
    if carrier_label in D.NEGATIVE_BY_CARRIER:
        neg.append(D.NEGATIVE_BY_CARRIER[carrier_label])
    if chosen.get("文字") == "不生成文字":
        neg.append("text, letters, calligraphy, signature, watermark")
    if chosen.get("金饰") == "不点金":
        neg.append("gold, metallic sheen, glitter")
    negative = _clean(neg)

    # --- 参数说明 ---
    lines = ["【中国风人体彩绘】方案：%s" % preset_name]
    if preset_note:
        lines.append("模板要点：%s" % preset_note)
    parts_pick = chosen.get("部位")
    if parts_pick == D.UNSET:
        parts_pick = ""
    lines.append("部位：%s" % (parts_pick or "未指定"))
    pattern_pick = " / ".join(
        chosen.get(f) for f in ("国风题材", "道教图式", "瑞兽灵禽", "植物仙草",
                                "暗八仙", "仙境典故", "衣冠纹样")
        if chosen.get(f) and chosen.get(f) != D.UNSET
    )
    lines.append("图案：%s" % (pattern_pick or "未指定"))
    lines.append("配色：%s｜技法：%s｜构图：%s" % (
        chosen.get("主色", D.UNSET), chosen.get("技法", D.UNSET), chosen.get("构图", D.UNSET)))
    lines.append("留白：%s｜金饰：%s｜文字：%s" % (
        chosen.get("留白", D.UNSET), chosen.get("金饰", D.UNSET), chosen.get("文字", D.UNSET)))
    lines.append("拍摄：%s / %s / %s / %s" % (
        chosen.get("光线", D.UNSET), chosen.get("镜头", D.UNSET),
        chosen.get("色温", D.UNSET), chosen.get("机位", D.UNSET)))

    notes = []
    for f in D.FIELD_ORDER:
        item = _entry(f, chosen.get(f))
        if item and item.get("note"):
            notes.append("· %s：%s" % (item["zh"], item["note"]))
    if notes:
        lines.append("注意：")
        lines.extend(notes)

    if extra_text and _has_cjk(extra_text):
        lines.append("提示：附加描述含中文，多数模型英文更稳；可改写为英文后再用。")

    if values.get("合规确认") == "未确认":
        lines.append("⚠ 合规：尚未确认成年人 + 肖像/拍摄授权，发布前必须补齐。")
    else:
        lines.append("合规：已确认成年人 + 肖像/拍摄授权。")

    info = "\n".join([l for l in lines if l])
    return positive, fragment, negative, info


# 兼容旧命名
build_prompt = generate
