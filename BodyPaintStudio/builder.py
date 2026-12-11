# -*- coding: utf-8 -*-
"""人体彩绘 Studio —— 提示词构建。纯函数，可离线测试。"""

import json
import random
from collections import OrderedDict

try:
    from . import studio_spec as S
    from .paint_data import (
        STYLES, COVERAGE, QUALITY_POSITIVE, QUALITY_NEGATIVE, GUARD_NEGATIVE, detail_phrase,
        PHOTO_QUALITY_POSITIVE, PHOTO_QUALITY_NEGATIVE,
        MAKEUP_PRESETS, MAKEUP_BASE, EYESHADOWS, HAIR_MODES, HAIR_UNDERTONES,
    )
except ImportError:  # 独立测试
    import studio_spec as S
    from paint_data import (
        STYLES, COVERAGE, QUALITY_POSITIVE, QUALITY_NEGATIVE, GUARD_NEGATIVE, detail_phrase,
        PHOTO_QUALITY_POSITIVE, PHOTO_QUALITY_NEGATIVE,
        MAKEUP_PRESETS, MAKEUP_BASE, EYESHADOWS, HAIR_MODES, HAIR_UNDERTONES,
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

    # 出图类型：写真 = 完全不出任何彩绘标签
    is_photo = v["出图类型"] == "写真"

    # --- 1. 选定部位与风格 ------------------------------------------------
    selected = OrderedDict()
    if v["生成模式"] == "自动随机部位":
        pool = list(S.RANDOM_REGIONS)          # 面部不参与随机
        count = max(1, min(len(pool), int(v["随机部位数"])))
        for region in rng.sample(pool, count):
            selected[region] = rng.choice(S.STYLE_LABELS)
        warnings.append("面部不在自动随机范围内；要面部彩绘请切到「逐部位手选」。")
    elif v["生成模式"] in ("无", "不指定"):
        # 不做任何部位随机，也不看 16 个部位下拉；彩绘段整体为空
        warnings.append("生成模式为「%s」：不生成任何彩绘部位，彩绘段为空。" % v["生成模式"])
    else:
        for region in S.REGION_NAMES:
            choice = v["彩绘种类-%s" % region]
            if choice == "关闭":
                continue
            selected[region] = rng.choice(S.STYLE_LABELS) if choice == "随机图案" else choice

    coverage_label = v["覆盖形式"]
    coverage_key = S.COVERAGE_LABELS[coverage_label]
    if v["生成模式"] in ("无", "不指定"):
        coverage_key = None          # 这两个模式连「覆盖形式」的兜底也不做
    if not selected and coverage_key is not None:
        fallback = {"face": "面部", "upper_body": "胸部", "full_body": "背部"}[coverage_key]
        style = rng.choice(S.STYLE_LABELS)
        selected[fallback] = style
        warnings.append("未选任何部位，覆盖形式「%s」自动补上「%s × %s」。"
                        % (coverage_label, fallback, style))
    if not selected:
        warnings.append("未启用任何部位，彩绘提示词为空。")

    if is_photo:
        if selected:
            warnings.append("出图类型为「写真」：已忽略全部 %d 个彩绘部位与配色/技法/面积/排布/覆盖，"
                            "提示词不含任何彩绘标签。" % len(selected))
        selected = OrderedDict()

    # 模块里其它参数在这里统一解析（随机 → 具体值）
    palette_zh = _pick(rng, v["配色"], S.PALETTE_BY_ZH)
    technique_zh = _pick(rng, v["技法"], S.TECHNIQUE_BY_ZH)
    size_zh = _pick(rng, v["面积"], S.SIZES)
    layout_zh = _pick(rng, v["排布"], S.LAYOUTS)
    glow_zh = v["发光效果"]
    if glow_zh == "随机":
        glow_zh = rng.choice(list(S.GLOW.keys()))
    light_zh = _pick(rng, v["打光"], S.LIGHTING_BY_ZH)
    photo_zh = v["摄影风格"]
    if photo_zh == "随机":
        photo_zh = rng.choice(S.PHOTO_STYLE_POOL)
    photo_en = "" if photo_zh in ("不指定", "无") else S.PHOTO_STYLES.get(photo_zh, "")
    frame_zh = v["构图尺寸"]
    if frame_zh == "随机抽取":
        frame_zh = rng.choice(S.FRAME_POOL)
    frame_en, frame_px = S.FRAMES.get(frame_zh, ("", None))
    person_zh = v["人物"]
    eth_zh = _pick(rng, v["人种"], S.ETHNICITY)
    body_zh = _pick(rng, v["身材"], S.BODY_TYPES)
    skin_zh = _pick(rng, v["肤色"], S.SKIN_TONES)
    age_zh = v["年龄"]
    view_zh = _pick(rng, v["视角"], S.VIEWS)
    angle_zh = v["角度"]
    if angle_zh == "随机":
        angle_zh = rng.choice(S.ANGLE_SAFE)
    angle_en = S.ANGLES[angle_zh]
    expr_zh = v["表情"]
    if expr_zh == "随机":
        expr_zh = rng.choice(S.EXPRESSION_POOL)
    expr_en = "" if expr_zh == "不指定" else S.EXPRESSIONS.get(expr_zh, "")

    # 妆发：整体妆容预设 / 底妆质感 / 眼影色系 / 发色模式 / 发色色调
    makeup_preset_zh = _pick(rng, v["整体妆容预设"], MAKEUP_PRESETS)
    makeup_base_zh = _pick(rng, v["底妆质感"], MAKEUP_BASE)
    eyeshadow_zh = _pick(rng, v["眼影色系"], EYESHADOWS)
    hair_mode_zh = v["发色模式"]
    if hair_mode_zh == "随机":
        hair_mode_zh = rng.choice(list(HAIR_MODES))
    hair_undertone_zh = _pick(rng, v["发色色调"], HAIR_UNDERTONES)

    makeup_bits = []
    if makeup_preset_zh != "不指定":
        makeup_bits.append(MAKEUP_PRESETS[makeup_preset_zh])
    if makeup_base_zh != "不指定":
        makeup_bits.append(MAKEUP_BASE[makeup_base_zh])
    if eyeshadow_zh != "不指定":
        makeup_bits.append(EYESHADOWS[eyeshadow_zh])
    if makeup_preset_zh != "不指定" and (makeup_base_zh != "不指定" or eyeshadow_zh != "不指定"):
        warnings.append("「整体妆容预设」已经写了整套妆面，再叠「底妆质感 / 眼影色系」会互相覆盖；"
                        "想要干净妆面就把分项设为「不指定」。")
    if len(makeup_bits) == 1:
        makeup_text = "Makeup: " + makeup_bits[0]
    elif len(makeup_bits) > 1:
        makeup_text = "Makeup: " + ", ".join(makeup_bits[:-1]) + " and " + makeup_bits[-1]
    else:
        makeup_text = ""

    hair_undertone_en = "" if hair_undertone_zh == "不指定" else HAIR_UNDERTONES[hair_undertone_zh]
    if hair_mode_zh == "基础发色":
        if hair_undertone_en:
            warnings.append("「发色模式」是基础发色：已忽略「发色色调：%s」，要写色调请切到「进阶染发」。"
                            % hair_undertone_zh)
        hair_undertone_en = ""
    elif hair_mode_zh == "进阶染发" and not hair_undertone_en:
        warnings.append("「发色模式」是进阶染发，但「发色色调」是「不指定」：这一句没有色调词可写。")

    wear_zh = _pick(rng, v["服饰"], S.WARDROBE)
    bra_zh = _pick(rng, v["胸罩"], S.BRAS)
    pants_zh = _pick(rng, v["内裤"], S.PANTS)
    shoes_zh = _pick(rng, v["鞋类"], S.SHOES)
    pose_zh = _pick(rng, v["姿势"], S.POSES)
    # 四个姿势分类各自独立：每一类单独解析（随机只在该类内部抽），可同时使用
    lib_picks = []
    for cat, (table, ctrl) in S.LIB_GROUPS.items():
        choice = v[ctrl]
        if choice == "随机":
            choice = rng.choice(list(table.keys()))
        if choice in ("不指定", "无"):
            continue
        lib_picks.append((ctrl, choice, table.get(choice, "")))
    lib_pose_en = ", ".join(p[2] for p in lib_picks if p[2])
    lib_pose_zh = " / ".join("%s:%s" % (p[0], p[1]) for p in lib_picks) or "不指定"
    fusion_zh = v["融合姿势"]
    if fusion_zh == "随机":
        fusion_zh = rng.choice(S.FUSION_POSE_POOL)
    fusion_en = "" if fusion_zh == "不指定" else S.FUSION_POSES.get(fusion_zh, "")
    sex_zh = v["男女性爱姿势"]
    if sex_zh == "随机":
        sex_zh = rng.choice(S.SEX_POOL)
    sex_en = "" if sex_zh == "不指定" else S.SEX_POSES.get(sex_zh, "")
    mast_zh = v["自慰姿势"]
    if mast_zh == "随机":
        mast_zh = rng.choice(S.MASTURBATION_POOL)
    mast_en = "" if mast_zh == "不指定" else S.MASTURBATION_POSES.get(mast_zh, "")
    core_scene_zh = v["核心场景"]
    if core_scene_zh == "随机":
        core_scene_zh = rng.choice(S.SCENE_CORE_POOL)
    core_scene_en = "" if core_scene_zh == "不指定" else S.SCENE_CORE.get(core_scene_zh, "")
    inner_scene_zh = v["室内细分"]
    if inner_scene_zh == "随机":
        inner_scene_zh = rng.choice(S.SCENE_INDOOR_POOL)
    inner_scene_en = "" if inner_scene_zh == "不指定" else S.SCENE_INDOOR.get(inner_scene_zh, "")
    outdoor_scene_zh = v["室外细分"]
    if outdoor_scene_zh == "随机":
        outdoor_scene_zh = rng.choice(S.SCENE_OUTDOOR_POOL)
    outdoor_scene_en = "" if outdoor_scene_zh == "不指定" else S.SCENE_OUTDOOR.get(outdoor_scene_zh, "")
    erotic_scene_zh = v["情趣场景"]
    if erotic_scene_zh == "随机":
        erotic_scene_zh = rng.choice(S.SCENE_EROTIC_POOL)
    erotic_scene_en = "" if erotic_scene_zh == "不指定" else S.SCENE_EROTIC.get(erotic_scene_zh, "")
    mood_zh = v["氛围感觉"]
    if mood_zh == "随机":
        mood_zh = rng.choice(S.SCENE_MOOD_POOL)
    mood_en = "" if mood_zh == "不指定" else S.SCENE_MOOD.get(mood_zh, "")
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
    if is_photo:
        paint_tags_text = ""      # 写真模式：连「参数说明」里的彩绘标签也清空

    # --- 3. 人物 / 装扮 / 场景 --------------------------------------------
    person_en = S.PEOPLE[person_zh]
    # 双人/单数人物（男人、1个男人和1个女人…）与「成年女性」这类复数默认值不同，
    # 冠词与后面的 body / skin 也要跟着换，否则会写出 a man with a curvy figure 这种串味句。
    singular = person_en in ("a man and a woman", "one man", "one woman", "a man")
    if singular:
        subject = person_en
        lead = "%s of %s" % ("portrait photography" if is_photo else "body painting photography", subject)
    else:
        person_bits = [S.ETHNICITY[eth_zh], person_en]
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
        lead = "%s of %s" % ("portrait photography" if is_photo else "body painting photography", subject)
    age_en = S.AGE_RANGES.get(age_zh, "")
    if age_en:
        lead += ", " + age_en
    if S.VIEWS[view_zh]:
        lead += ", %s" % S.VIEWS[view_zh]
    if angle_en:
        lead += ", " + angle_en
    if expr_en:
        lead += ", with " + expr_en

    # --- 3a. 角度窗口与方向互斥检查（不改词，只提示） ---------------------
    if angle_zh == "平视 0 度":
        warnings.append("角度「平视 0°」是原文判定的失败档：上仰侧一半画面会变成地面，建议回到 5–15°。")
    if angle_zh == "上仰 25 度":
        warnings.append("上仰 25° 超出 5–15° 安全区，脸会被压成下巴。")
    if angle_zh == "下俯 70 度":
        warnings.append("下俯 70° 超出 30–55° 可用区，会接近平铺视角、人物立不住。")
    if angle_zh in S.ANGLE_UP and view_zh == "高角度":
        warnings.append("角度是「上仰」而「视角」写了「高角度」：方向相反，两句会互相抵消。")
    if angle_zh in S.ANGLE_DOWN and view_zh == "低角度":
        warnings.append("角度是「下俯」而「视角」写了「低角度」：方向相反，两句会互相抵消。")

    if photo_en:
        warnings.append("摄影风格自带布光/色彩/景深；与「打光」「配色」同时指定会叠加或打架，必要时把其一设为不指定。")

    if v["人物"] == "不指定" and v["人种"] == "不指定":
        warnings.append("「人物」和「人种」都不指定时会生成 a figure，人物形象完全交给模型。")

    # 人物形态与身材/肤色/视角的搭配检查
    if singular:
        if body_zh != "不指定":
            warnings.append("「人物」选的是%s，身材「%s」只写了单个人，已忽略该描述。"
                            % (person_zh, body_zh))
        if view_zh in ("左侧", "右侧", "四分之三侧面"):
            warnings.append("多人或单数人物下，「视角」写成「%s」容易让模型只画一个人。" % view_zh)
    if age_zh == "18-20" and person_zh in ("成年女性", "成年男性"):
        warnings.append("年龄 18-20 与「%s」并存：模型可能往更小画，建议人物选「男人/1个女人」这类中性项。" % person_zh)

    scene_bits = []
    if v["场景类型"] == "室内":
        scene_bits = [S.INDOOR[indoor_zh]] if S.INDOOR[indoor_zh] else []
        if not scene_bits and not erotic_scene_en:
            warnings.append("场景类型为室内，但「室内场景」是「不指定」。")
    elif v["场景类型"] == "室外":
        scene_bits = [S.OUTDOOR[outdoor_zh]] if S.OUTDOOR[outdoor_zh] else []
        if not scene_bits and not erotic_scene_en:
            warnings.append("场景类型为室外，但「室外场景」是「不指定」。")
    else:  # 都适用
        pool = [x for x in (S.INDOOR[indoor_zh], S.OUTDOOR[outdoor_zh]) if x]
        if pool:
            scene_bits = [rng.choice(pool)]

    if erotic_scene_en and scene_bits:
        # 「室内/室外场景」默认就是「随机」，不拦的话会和情趣场景各出一句地点、互相打架。
        # 既然用户明确选了情趣场景，就让情趣场景优先，这里直接丢掉通用户外/室内地点。
        scene_bits = []
        warnings.append("「情趣场景」优先：已忽略「室内/室外场景」给出的地点，避免一句里两个地点。")

    if core_scene_en and scene_bits:
        warnings.append("「核心场景」与「室内/室外场景」同时给了地点，两句会互相排斥，建议只留一个。")
    if inner_scene_en and (core_scene_en or scene_bits):
        warnings.append("「室内细分」与其它场景地点同时出现会打架，建议只留一个。")
    if outdoor_scene_en and (core_scene_en or inner_scene_en or scene_bits):
        warnings.append("「室外细分」与其它场景地点同时出现会打架，建议只留一个。")
    if erotic_scene_en and (core_scene_en or inner_scene_en or outdoor_scene_en):
        warnings.append("「情趣场景」与其它场景地点同时出现会打架，建议只留一个。")
    if erotic_scene_en and v["艺术向保护"] == "开启":
        warnings.append("「情趣场景」与「艺术向保护」开启互相抵消：负向词里有 bedroom setting / "
                        "lingerie / nsfw 等，会把这类场景压掉，要出这类场景请把保护设为「关闭」。")

    # 基础「姿势」默认是「自然站立」；选了融合 / 性爱 / 自慰姿势时它会和完整体位打架，这里让位。
    base_pose_en = S.POSES[pose_zh]
    if fusion_en or sex_en or mast_en:
        if pose_zh == "自然站立":
            base_pose_en = ""
            warnings.append("已忽略默认的「姿势：自然站立」——融合 / 性爱 / 自慰三组姿势各自自带完整体位。")
        elif base_pose_en:
            warnings.append("「姿势」写的是%s，与融合 / 性爱 / 自慰三组姿势同时出现会互相拉扯，"
                            "建议把「姿势」设为「不指定」。" % pose_zh)

    wardrobe_bits = _clean([
        ("hair with %s" % hair_undertone_en) if hair_undertone_en else "",
        base_pose_en,
        lib_pose_en,
        fusion_en,
        sex_en,
        mast_en,
        S.WARDROBE[wear_zh],
        S.BRAS.get(bra_zh, ""),
        S.PANTS.get(pants_zh, ""),
        S.SHOES[shoes_zh],
        S.PROPS[prop_zh],
        scene_bits[0] if scene_bits else "",
        core_scene_en,
        inner_scene_en,
        outdoor_scene_en,
        erotic_scene_en,
        S.LIGHTING_BY_ZH.get(light_zh, ("", ""))[1],
    ])

    # --- 4. 组装 ----------------------------------------------------------
    chunks = [lead + "."]
    if photo_en:
        chunks.append(photo_en[0].upper() + photo_en[1:] + ".")
    if makeup_text:
        chunks.append(makeup_text + ".")
    if paint_fragment:
        chunks.append(paint_fragment)
    if wardrobe_bits:
        chunks.append(wardrobe_bits + ".")
    if mood_en:
        chunks.append(mood_en[0].upper() + mood_en[1:] + ".")
    extra = (v.get("额外描述") or "").strip()
    if extra:
        chunks.append(extra if extra.endswith(".") else extra + ".")
    if frame_en:
        chunks.append(frame_en[0].upper() + frame_en[1:] + ".")
    if v["画质词"] == "开启":
        chunks.append((PHOTO_QUALITY_POSITIVE if is_photo else QUALITY_POSITIVE) + ".")
    positive = " ".join(c.strip() for c in chunks if c.strip())

    if is_photo:
        # 写真：完全不掺彩绘指纹——正向无彩绘词，负向也不带 paint 类词，反而把彩绘压掉
        negatives = [PHOTO_QUALITY_NEGATIVE,
                     "body paint, painted skin, face paint, tattoo, body art"]
        if v["艺术向保护"] == "开启":
            negatives.append(GUARD_NEGATIVE)
    else:
        negatives = [QUALITY_NEGATIVE]
        negatives.extend(style_negatives)
        if v["艺术向保护"] == "开启":
            negatives.append(GUARD_NEGATIVE)
    negative = _dedupe(", ".join(negatives))

    if selected and S.WARDROBE[wear_zh]:
        warnings.append("服饰可能遮挡彩绘；本节点不会自动去除衣物。")
    if lib_pose_en:
        warnings.append("体式会与基础「姿势」各出一句，可能互相拉扯；"
                        "只想保留体式时把「姿势」设成「不指定」。")
    if len(lib_picks) > 1:
        warnings.append("同时选了 %d 类体式（%s），一张图里通常会互相打架，建议只留一类。"
                        % (len(lib_picks), "、".join(p[0] for p in lib_picks)))
    if fusion_en:
        if lib_pose_en:
            warnings.append("「融合姿势」本身已含体式，再叠「瑜伽 / 健身 / 体操 / 一字马」会各写一句、互相拉扯，"
                            "建议只留融合姿势。")
        if v["艺术向保护"] == "开启":
            warnings.append("「融合姿势」与「艺术向保护」开启互相抵消：负向词里有 explicit nudity / sexualized pose / "
                            "nsfw 等，会把动作压掉，要出这类画面请把保护设为「关闭」。")
        if person_zh in ("成年女性", "1个女人"):
            warnings.append("「融合姿势」自带男性插入，但「人物」是%s：单人画法会让模型省掉男方或长出多余肢体，"
                            "建议把「人物」设为「1个男人和1个女人」。" % person_zh)
    if mast_en:
        if fusion_en:
            warnings.append("「自慰姿势」是单人自慰、「融合姿势」是双人插入：同选会写出两套互斥的动作，"
                            "建议只留一个。")
        if v["艺术向保护"] == "开启":
            warnings.append("「自慰姿势」与「艺术向保护」开启互相抵消：负向词里有 explicit nudity / sexualized pose / "
                            "nsfw 等，会把动作压掉，要出这类画面请把保护设为「关闭」。")
        if person_zh in ("1个男人和1个女人", "1个男人", "男人"):
            warnings.append("「自慰姿势」写的是她一个人，「人物」现在是%s：建议改回「成年女性」或「1个女人」。" % person_zh)
    if sex_en:
        if fusion_en or mast_en:
            warnings.append("「男女性爱姿势」是双人正戏，和「融合姿势」（双人插入）或「自慰姿势」（单人）"
                            "同时选会写出两套动作，建议只留一个。")
        if v["艺术向保护"] == "开启":
            warnings.append("「男女性爱姿势」与「艺术向保护」开启互相抵消：负向词里有 explicit nudity / "
                            "sexualized pose / nsfw 等，会把动作压掉，要出这类画面请把保护设为「关闭」。")
        if person_zh in ("成年女性", "1个女人"):
            warnings.append("「男女性爱姿势」是双人动作，但「人物」是%s：单人画法会让模型省掉男方或长出多余肢体，"
                            "建议把「人物」设为「1个男人和1个女人」。" % person_zh)
    if coverage_key == "full_body":
        warnings.append("全身彩绘细节密，建议出图边长不低于 1024，否则图案容易糊。")

    info = OrderedDict([
        ("出图类型", v["出图类型"]),
        ("生成模式", v["生成模式"]),
        ("部位", records),
        ("配色", palette_zh),
        ("技法", technique_zh),
        ("面积", size_zh),
        ("排布", layout_zh),
        ("发光效果", glow_zh),
        ("覆盖形式", coverage_label),
        ("人物", "%s / %s / 年龄 %s / %s / %s / %s / 角度 %s"
         % (person_zh, eth_zh, age_zh, body_zh, skin_zh, view_zh, angle_zh)),
        ("表情", expr_zh),
        ("妆发", "整体妆容预设 %s / 底妆质感 %s / 眼影色系 %s / 发色模式 %s / 发色色调 %s"
         % (makeup_preset_zh, makeup_base_zh, eyeshadow_zh, hair_mode_zh, hair_undertone_zh)),
        ("装扮", "服饰 %s / 胸罩 %s / 内裤 %s / 鞋类 %s"
         % (wear_zh, bra_zh, pants_zh, shoes_zh)),
        ("姿势", pose_zh),
        ("体式", lib_pose_zh),
        ("融合姿势", fusion_zh),
        ("男女性爱姿势", sex_zh),
        ("自慰姿势", mast_zh),
        ("场景类型", v["场景类型"]),
        ("室内场景", indoor_zh),
        ("室外场景", outdoor_zh),
        ("道具", prop_zh),
        ("核心场景", core_scene_zh),
        ("室内细分", inner_scene_zh),
        ("室外细分", outdoor_scene_zh),
        ("情趣场景", erotic_scene_zh),
        ("摄影风格", photo_zh),
        ("氛围感觉", mood_zh),
        ("打光", light_zh),
        ("构图尺寸", frame_zh if frame_px else "%s（不写尺寸词）" % frame_zh),
        ("建议出图尺寸", frame_px or "跟随外部尺寸节点"),
        ("细节密度", int(v["细节密度"])),
        ("艺术向保护", v["艺术向保护"]),
        ("seed", seed),
        ("彩绘标签", paint_tags_text),
        ("提示", warnings),
    ])
    return positive, paint_fragment, negative, json.dumps(info, ensure_ascii=False, indent=2)