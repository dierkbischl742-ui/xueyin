# -*- coding: utf-8 -*-
"""人体彩绘 Studio —— 提示词构建。纯函数，可离线测试。"""

import json
import random
from collections import OrderedDict

try:
    from . import studio_spec as S
    from .paint_data import (
        STYLES, COVERAGE, QUALITY_POSITIVE, QUALITY_NEGATIVE, GUARD_NEGATIVE, detail_phrase,
    )
except ImportError:  # 独立测试
    import studio_spec as S
    from paint_data import (
        STYLES, COVERAGE, QUALITY_POSITIVE, QUALITY_NEGATIVE, GUARD_NEGATIVE, detail_phrase,
    )


def _style_core(style_zh):
    """风格提示词的第一句，用作单部位描述的主干。"""
    return STYLES[S.STYLE_ORDER[S.STYLE_LABELS.index(style_zh)]]["prompt"].split(",")[0].strip()


def _pick(rng, value, mapping):
    """'随机' 时从映射里随机取一个（跳过「不指定」）。"""
    if value != "随机":
        return value
    pool = [k for k in mapping if k != "不指定"] or list(mapping)
    return rng.choice(pool)


def _clean(parts):
    return ", ".join(p.strip() for p in parts if p and p.strip())


def _article(word):
    # 只看首字母是否元音，用于 a / an
    return "an" if word[:1].lower() in "aeiou" else "a"


def _dedupe(text):
    seen, out = set(), []
    for chunk in text.split(","):
        key = chunk.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(chunk.strip())
    return ", ".join(out)


def generate(values):
    """按控件取值返回 (正向, 彩绘片段, 负向, 说明JSON)。"""
    v = dict(S.defaults())
    v.update({k: val for k, val in (values or {}).items() if k in v})

    seed = int(v.get("seed") or 0)
    rng = random.Random(seed)
    warnings = []

    # --- 1. 选定部位与风格 ------------------------------------------------
    selected = OrderedDict()
    if v["生成模式"] == "自动随机部位":
        pool = list(S.RANDOM_REGIONS)          # 面部不参与随机
        count = max(1, min(len(pool), int(v["随机部位数"])))
        for region in rng.sample(pool, count):
            selected[region] = rng.choice(S.STYLE_LABELS)
        warnings.append("面部不在自动随机范围内；要面部彩绘请切到「逐部位手选」。")
    else:
        for region in S.REGION_NAMES:
            choice = v["彩绘种类-%s" % region]
            if choice == "关闭":
                continue
            selected[region] = rng.choice(S.STYLE_LABELS) if choice == "随机图案" else choice

    coverage_label = v["覆盖形式"]
    coverage_key = S.COVERAGE_LABELS[coverage_label]
    if not selected and coverage_key is not None:
        fallback = {"face": "面部", "upper_body": "胸部", "full_body": "背部"}[coverage_key]
        style = rng.choice(S.STYLE_LABELS)
        selected[fallback] = style
        warnings.append("未选任何部位，覆盖形式「%s」自动补上「%s × %s」。"
                        % (coverage_label, fallback, style))
    if not selected:
        warnings.append("未启用任何部位，彩绘提示词为空。")

    # 模块里其它参数在这里统一解析（随机 → 具体值）
    palette_zh = _pick(rng, v["配色"], S.PALETTE_BY_ZH)
    technique_zh = _pick(rng, v["技法"], S.TECHNIQUE_BY_ZH)
    size_zh = _pick(rng, v["面积"], S.SIZES)
    layout_zh = _pick(rng, v["排布"], S.LAYOUTS)
    glow_zh = v["发光效果"]
    if glow_zh == "随机":
        glow_zh = rng.choice(list(S.GLOW.keys()))
    light_zh = _pick(rng, v["打光"], S.LIGHTING_BY_ZH)
    person_zh = v["人物"]
    eth_zh = _pick(rng, v["人种"], S.ETHNICITY)
    body_zh = _pick(rng, v["身材"], S.BODY_TYPES)
    skin_zh = _pick(rng, v["肤色"], S.SKIN_TONES)
    view_zh = _pick(rng, v["视角"], S.VIEWS)
    wear_zh = _pick(rng, v["服饰"], S.WARDROBE)
    shoes_zh = _pick(rng, v["鞋类"], S.SHOES)
    pose_zh = _pick(rng, v["姿势"], S.POSES)
    prop_zh = _pick(rng, v["道具"], S.PROPS)
    indoor_zh = _pick(rng, v["室内场景"], S.INDOOR)
    outdoor_zh = _pick(rng, v["室外场景"], S.OUTDOOR)

    # --- 2. 彩绘部分 -------------------------------------------------------
    paint_tags = ["body painting", "painted on skin"]
    part_desc = []
    records = []
    style_negatives = []
    for region, style_zh in selected.items():
        place, extra_tag = S.REGIONS[region]
        if extra_tag:
            paint_tags.append(extra_tag)
        style_idx = S.STYLE_LABELS.index(style_zh)
        style_id = S.STYLE_ORDER[style_idx]
        part_desc.append("%s on %s" % (_style_core(style_zh), place))
        style_negatives.append(STYLES[style_id]["negative"])
        records.append({"部位": region, "风格": style_zh, "英文风格ID": style_id})

    palette_id, palette_en = S.PALETTE_BY_ZH[palette_zh]
    technique_id, technique_en = S.TECHNIQUE_BY_ZH[technique_zh]
    if palette_id == "uv_neon":
        paint_tags.append("uv-reactive paint")
    if technique_id == "airbrush":
        paint_tags.append("airbrushed finish")

    sentences = [detail_phrase(int(v["细节密度"]))]
    if selected:
        sentences.append(palette_en)
        sentences.append(technique_en)
        sentences.extend(part_desc)
        sentences.append(S.SIZES[size_zh])
        sentences.append(S.LAYOUTS[layout_zh])
        if S.GLOW[glow_zh]:
            sentences.append(S.GLOW[glow_zh])
            paint_tags.append("glowing paint")
    if coverage_key is not None:
        sentences.append(COVERAGE[coverage_key][1])

    paint_fragment = _clean(sentences)
    if paint_fragment and "body paint" not in paint_fragment:
        paint_fragment = "body painting, " + paint_fragment
    if paint_fragment:
        paint_fragment += "."
    if not selected:
        paint_fragment = ""
    paint_tags_text = _dedupe(", ".join(paint_tags))

    # --- 3. 人物 / 装扮 / 场景 --------------------------------------------
    person_bits = [S.ETHNICITY[eth_zh], S.PEOPLE[person_zh]]
    subject = " ".join(x for x in person_bits if x)
    body_en = S.BODY_TYPES.get(body_zh, "")
    skin_en = S.SKIN_TONES.get(skin_zh, "")
    descriptors = [x for x in (body_en, skin_en) if x]
    if subject:
        subject = _article(subject) + " " + subject
        if descriptors:
            subject += " with " + " and ".join(descriptors)
    elif descriptors:
        subject = "a figure with " + " and ".join(descriptors)
    else:
        subject = "a figure"
    lead = "body painting photography of %s" % subject
    if S.VIEWS[view_zh]:
        lead += ", %s" % S.VIEWS[view_zh]

    scene_bits = []
    if v["场景类型"] == "室内":
        scene_bits = [S.INDOOR[indoor_zh]] if S.INDOOR[indoor_zh] else []
        if not scene_bits:
            warnings.append("场景类型为室内，但「室内场景」是「不指定」。")
    elif v["场景类型"] == "室外":
        scene_bits = [S.OUTDOOR[outdoor_zh]] if S.OUTDOOR[outdoor_zh] else []
        if not scene_bits:
            warnings.append("场景类型为室外，但「室外场景」是「不指定」。")
    else:  # 都适用
        pool = [x for x in (S.INDOOR[indoor_zh], S.OUTDOOR[outdoor_zh]) if x]
        if pool:
            scene_bits = [rng.choice(pool)]

    wardrobe_bits = _clean([
        S.POSES[pose_zh],
        S.WARDROBE[wear_zh],
        S.SHOES[shoes_zh],
        S.PROPS[prop_zh],
        scene_bits[0] if scene_bits else "",
        S.LIGHTING_BY_ZH[light_zh][1],
    ])

    # --- 4. 组装 ----------------------------------------------------------
    chunks = [lead + "."]
    if paint_fragment:
        chunks.append(paint_fragment)
    if wardrobe_bits:
        chunks.append(wardrobe_bits + ".")
    extra = (v.get("额外描述") or "").strip()
    if extra:
        chunks.append(extra if extra.endswith(".") else extra + ".")
    if v["画质词"] == "开启":
        chunks.append(QUALITY_POSITIVE + ".")
    positive = " ".join(c.strip() for c in chunks if c.strip())

    negatives = [QUALITY_NEGATIVE]
    negatives.extend(style_negatives)
    if v["艺术向保护"] == "开启":
        negatives.append(GUARD_NEGATIVE)
    negative = _dedupe(", ".join(negatives))

    if selected and S.WARDROBE[wear_zh]:
        warnings.append("服饰可能遮挡彩绘；本节点不会自动去除衣物。")
    if coverage_key == "full_body":
        warnings.append("全身彩绘细节密，建议出图边长不低于 1024，否则图案容易糊。")

    info = OrderedDict([
        ("生成模式", v["生成模式"]),
        ("部位", records),
        ("配色", palette_zh),
        ("技法", technique_zh),
        ("面积", size_zh),
        ("排布", layout_zh),
        ("发光效果", glow_zh),
        ("覆盖形式", coverage_label),
        ("人物", "%s / %s / %s / %s / %s" % (person_zh, eth_zh, body_zh, skin_zh, view_zh)),
        ("服饰与鞋类", "%s / %s" % (wear_zh, shoes_zh)),
        ("姿势", pose_zh),
        ("场景类型", v["场景类型"]),
        ("室内场景", indoor_zh),
        ("室外场景", outdoor_zh),
        ("道具", prop_zh),
        ("打光", light_zh),
        ("细节密度", int(v["细节密度"])),
        ("艺术向保护", v["艺术向保护"]),
        ("seed", seed),
        ("彩绘标签", paint_tags_text),
        ("提示", warnings),
    ])
    return positive, paint_fragment, negative, json.dumps(info, ensure_ascii=False, indent=2)