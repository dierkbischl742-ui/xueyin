# -*- coding: utf-8 -*-
"""国风人体彩绘 · Studio —— 提示词构建（纯函数，可离线单测）

generate(values) -> (正向提示词, 彩绘片段, 负向提示词, 参数说明)

设计原则
    · 部位 × 图案 是第一优先级：先定画在哪，再定画什么；
    · 「随机」由 seed 驱动，同参数 + 同种子可复现；
    · 场景 / 氛围感觉 / 情趣场景 各自独立成组，互不吞并；
    · 情趣场景是特选档：开启时「艺术向保护」自动降级为「不露骨」底线。
"""

import random
from collections import OrderedDict

try:
    from . import guofeng_studio_data as D
except ImportError:  # 脱离包上下文（离线测试 / 直接运行）
    import guofeng_studio_data as D

REGION_FIELD = "彩绘种类-%s"

DEFAULT_SELECTION = {
    "模板": D.CUSTOM,
    "生成模式": "自动随机部位",
    "随机部位数": 4,
    "国风流派": "水墨国画",
    "摄影风格": D.RANDOM,
    "氛围感觉": D.RANDOM,
    "氛围辅": D.UNSET,
    "配色": "青花蓝",
    "技法": "细笔勾线",
    "面积": "中面积",
    "排布": "顺肌理走",
    "人物": "东方面孔成年女性",
    "人种": "中国人",
    "年龄": "20-30",
    "身材": D.UNSET,
    "肤色": "自然光肤色",
    "视角": "四分之三侧面",
    "表情": D.UNSET,
    "笔画气质": "女子纤细笔调",
    "发式": D.UNSET,
    "发饰": D.UNSET,
    "妆容": "淡扫胭脂",
    "眼妆": D.UNSET,
    "唇色": "朱砂",
    "视线方向": D.UNSET,
    "情绪姿态": D.UNSET,
    "身体轴线": "偏转15度",
    "服饰": "汉服·齐胸襦裙",
    "鞋类": "绣花布鞋",
    "胸罩": "无",
    "内裤": "无",
    "配饰": D.UNSET,
    "衣料": "真丝",
    "穿衣状态": "整齐",
    "姿势": "自然站立",
    "国风身段": D.UNSET,
    "手势": D.UNSET,
    "道具": "无",
    "健身姿势": D.UNSET,
    "体操姿势": D.UNSET,
    "一字马姿势": D.UNSET,
    "融合姿势": D.UNSET,
    "场景类型": "国风室内",
    "国风室内": D.UNSET,
    "国风室外": D.UNSET,
    "国风半室外": D.UNSET,
    "现代室内": D.UNSET,
    "现代室外": D.UNSET,
    "时间": D.UNSET,
    "季节": D.UNSET,
    "天气": D.UNSET,
    "环境元素": "香烟缭绕",
    "前景遮挡": D.UNSET,
    "背景处理": "虚化",
    "影像质感": D.UNSET,
    "光线氛围": "柔和散射光",
    "色温": "中性4500-5000K",
    "打光": "柔和散射光",
    "画面对比": D.UNSET,
    "颗粒质感": D.UNSET,
    "情趣开关": "关闭",
    "情趣场景": D.UNSET,
    "情趣氛围": D.UNSET,
    "情趣光线": D.UNSET,
    "情趣强度": "中等",
    "情趣道具": "无",
    "私密感": "私密空间",
    "布料氛围": "丝绸",
    "载体": "人体国画",
    "覆盖形式": "分部位",
    "发光效果": "关闭",
    "出图类型": "彩绘",
    "国风题材": D.UNSET,
    "道教图式": D.UNSET,
    "瑞兽灵禽": D.UNSET,
    "植物仙草": D.UNSET,
    "暗八仙": D.UNSET,
    "仙境典故": D.UNSET,
    "衣冠纹样": D.UNSET,
    "构图": "脊柱中轴对称",
    "留白": "留白40%",
    "金饰": "金仅走线",
    "文字": "不生成文字",
    "机位": D.UNSET,
    "角度": D.UNSET,
    "镜头": "85mm f/8",
    "构图尺寸": "跟随预设",
    "艺术向保护": "开启",
    "画质词": "开启",
    "细节密度": 6,
    "关节处理": "关节微屈",
    "合规确认": "已确认成年授权",
    "附加描述": "",
    "seed": 0,
}

for _region in D.REGION_NAMES:
    DEFAULT_SELECTION[REGION_FIELD % _region] = "关闭"

# 默认就开 4 个部位：与「随机部位数 4」对得上，开箱即用
for _region in ("背部", "肩部", "左手臂", "腰侧"):
    DEFAULT_SELECTION[REGION_FIELD % _region] = D.RANDOM_PATTERN

_SKIP = (None, "", D.UNSET, D.CUSTOM, "无", "跟随预设")
_MOTIF_RANDOM = D.RANDOM_PATTERN
FRAME_POOL = [k for k, (text, _) in D.FRAMES.items() if text]

# ---------------------------------------------------------------------------
# 「随机」的抽取值来源（每个下拉都能被随机，随机结果由 seed 决定）
# ---------------------------------------------------------------------------
GENERIC_RANDOM = OrderedDict([
    ("国风流派", D.SCHOOLS),
    ("摄影风格", D.PHOTO_STYLES),
    ("配色", D.PALETTES),
    ("技法", D.TECHNIQUES),
    ("面积", D.SIZES),
    ("排布", D.LAYOUTS),
    ("人物", D.SUBJECTS),
    ("人种", D.ETHNICITY),
    ("年龄", D.AGE_RANGES),
    ("身材", D.BODY_TYPES),
    ("肤色", D.SKIN_TONES),
    ("视角", D.VIEWS),
    ("表情", D.EXPRESSIONS),
    ("笔画气质", D.TONES),
    ("发式", D.HAIRSTYLES),
    ("发饰", D.HAIR_ORNAMENTS),
    ("妆容", D.MAKEUPS),
    ("眼妆", D.EYE_MAKEUPS),
    ("唇色", D.LIP_COLORS),
    ("视线方向", D.GAZE),
    ("情绪姿态", D.EMOTION_STANCE),
    ("身体轴线", D.BODY_AXIS),
    ("服饰", D.WARDROBE),
    ("鞋类", D.SHOES),
    ("胸罩", D.BRAS),
    ("内裤", D.PANTS),
    ("配饰", D.ACCESSORIES),
    ("衣料", D.FABRICS),
    ("穿衣状态", D.WEAR_STATES),
    ("姿势", D.POSES),
    ("国风身段", D.GUOFENG_POSES),
    ("手势", D.HAND_POSES),
    ("道具", D.PROPS),
    ("健身姿势", D.POSES_FITNESS),
    ("体操姿势", D.POSES_GYMNASTICS),
    ("一字马姿势", D.POSES_SPLIT),
    ("国风室内", D.GUOFENG_INDOOR),
    ("国风室外", D.GUOFENG_OUTDOOR),
    ("国风半室外", D.GUOFENG_SEMI),
    ("现代室内", D.MODERN_INDOOR),
    ("现代室外", D.MODERN_OUTDOOR),
    ("时间", D.TIMES),
    ("季节", D.SEASONS),
    ("天气", D.WEATHERS),
    ("环境元素", D.ENV_ELEMENTS),
    ("前景遮挡", D.FOREGROUNDS),
    ("背景处理", D.BACKGROUNDS),
    ("氛围感觉", D.MOODS),
    ("氛围辅", D.MOODS),
    ("影像质感", D.IMAGE_TEXTURES),
    ("光线氛围", D.LIGHT_MOODS),
    ("色温", D.WHITE_BALANCE),
    ("打光", D.CAMERA_LIGHTS),
    ("画面对比", D.CONTRASTS),
    ("颗粒质感", D.GRAINS),
    ("情趣场景", D.SENSUAL_SCENES),
    ("情趣氛围", D.SENSUAL_MOODS),
    ("情趣光线", D.SENSUAL_LIGHTS),
    ("情趣强度", D.SENSUAL_LEVELS),
    ("情趣道具", D.SENSUAL_PROPS),
    ("私密感", D.PRIVACY),
    ("布料氛围", D.FABRIC_FEELS),
    ("载体", D.CARRIERS),
    ("构图", D.COMPOSITIONS),
    ("留白", D.WHITESPACE),
    ("金饰", D.GOLD),
    ("文字", D.TEXTS),
    ("机位", D.CAMERA_ANGLES),
    ("角度", D.ANGLES),
    ("镜头", D.LENSES),
    ("关节处理", D.JOINTS),
])

# 只有中文标签、没有英文片段字段（随机只影响「参数说明」与面板显示）
LABEL_ONLY_POOLS = OrderedDict([
    ("覆盖形式", ["分部位", "面部重点", "上半身", "全身"]),
    ("出图类型", ["彩绘", "写真"]),
])

# 控制型下拉：随机时从这些取值里抽
CONTROL_POOLS = OrderedDict([
    ("生成模式", ["自动随机部位", "逐部位手选"]),
    ("场景类型", ["国风室内", "国风室外", "国风半室外", "现代室内", "现代室外"]),
    ("情趣开关", ["关闭", "开启"]),
    ("艺术向保护", ["开启", "关闭"]),
    ("画质词", ["开启", "关闭"]),
    ("合规确认", ["已确认成年授权"]),
])


def _pool_from_map(mapping):
    """可抽的标签：去掉「不指定 / 随机」与英文为空的（如「无」）。"""
    out = []
    for key, value in mapping.items():
        if key in (D.UNSET, D.RANDOM, D.CUSTOM):
            continue
        if isinstance(value, str) and not value.strip():
            continue
        out.append(key)
    return out


def _resolve_random(merged, rng, notes):
    """把每个字段上的「随机」解析成具体取值（seed 决定，可复现）。"""
    for field, mapping in GENERIC_RANDOM.items():
        if merged.get(field) != D.RANDOM:
            continue
        pool = _pool_from_map(mapping)
        if not pool:
            continue
        pick = rng.choice(pool)
        merged[field] = pick
        notes[field] = pick
    for field, pool in LABEL_ONLY_POOLS.items():
        if merged.get(field) != D.RANDOM:
            continue
        pick = rng.choice(pool)
        merged[field] = pick
        notes[field] = pick
    for field, pool in CONTROL_POOLS.items():
        if merged.get(field) != D.RANDOM:
            continue
        pick = rng.choice(pool)
        merged[field] = pick
        notes[field] = pick
    if merged.get("构图尺寸") == D.RANDOM:
        pick = rng.choice(FRAME_POOL)
        merged["构图尺寸"] = pick
        notes["构图尺寸"] = pick


def _has_cjk(text):
    return any("\u4e00" <= ch <= "\u9fff" for ch in text or "")


def _clean(parts):
    """逗号切片去重拼接：既去掉空片段，也不会重复写同一个短语。"""
    out, seen = [], set()
    for part in parts:
        if not part:
            continue
        for chunk in str(part).split(","):
            text = chunk.strip()
            if not text:
                continue
            key = text.lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(text)
    return ", ".join(out)


def _random_pool(mapping):
    return [k for k in mapping if k not in (D.UNSET, D.RANDOM)]


def _pick(mapping, label, rng, note_bucket=None, field=None):
    """把一个下拉值解析成英文短语；处理「随机」「不指定」「无」。"""
    if label in (None, "", D.UNSET, "无", D.CUSTOM):
        return ""
    if label == D.RANDOM:
        pool = _random_pool(mapping)
        if not pool:
            return ""
        pick = rng.choice(pool)
        if note_bucket is not None and field:
            note_bucket[field] = pick
        return mapping[pick]
    return mapping.get(label, "")


def _preset_merge(values):
    """预设先铺底；用户显式改过的字段覆盖预设（与默认值不同即视为改过）。"""
    preset_name = values.get("模板", D.CUSTOM) or D.CUSTOM
    merged = {}
    extra = note = ""
    preset_fields = set()
    if preset_name != D.CUSTOM and preset_name in D.PRESETS:
        preset = D.PRESETS[preset_name]
        for key, value in preset.items():
            if not key.startswith("_"):
                merged[key] = value
                preset_fields.add(key)
        extra = preset.get("_extra", "")
        note = preset.get("_note", "")
    for field, default in DEFAULT_SELECTION.items():
        if field in ("模板", "附加描述", "seed"):
            continue
        value = values.get(field)
        if value in (None, "", D.UNSET, D.CUSTOM):
            continue
        if field in preset_fields and value == default:
            continue  # 用户没动过 → 预设优先
        merged[field] = value
    merged["模板"] = preset_name
    return preset_name, merged, extra, note


def _resolve_paint(values, merged, rng, notes):
    """部位 × 图案：返回 (片段列表, 部位清单, 提示行)。"""
    mode = merged.get("生成模式", "自动随机部位")
    picked = []
    for region in D.REGION_NAMES:
        raw = merged.get(REGION_FIELD % region, "关闭")
        if raw in ("关闭", "", None):
            continue
        if raw == _MOTIF_RANDOM:
            motif = rng.choice(D.MOTIF_NAMES)
        else:
            motif = raw
        picked.append((region, motif))

    lines = []
    if mode != "逐部位手选":
        want = int(merged.get("随机部位数") or 4)
        want = max(1, min(want, len(D.RANDOM_REGIONS)))
        if not picked:
            # 一个部位都没开 → 按 seed 随机补齐
            pool = list(D.RANDOM_REGIONS)
            rng.shuffle(pool)
            picked = [(r, rng.choice(D.MOTIF_NAMES)) for r in pool[:want]]
            lines.append("提示：所有「彩绘种类」都是关闭，已按种子随机补了 %d 个部位。" % len(picked))
        elif len(picked) < want:
            lines.append("提示：可选部位只有 %d 个，少于「随机部位数 %d」；"
                         "想画更多部位请把其余部位打开。" % (len(picked), want))
        elif len(picked) > want:
            rng.shuffle(picked)
            dropped = [r for r, _ in picked[want:]]
            picked = picked[:want]
            lines.append("提示：可选部位 %d 个，按「随机部位数 %d」保留了 %d 个"
                         "（随机去掉：%s）。" % (len(picked) + len(dropped), want, want,
                                               "、".join(dropped)))

    fragment_parts = []
    detail = []
    for region, motif in picked:
        fragment_parts.append("%s painted on %s" % (D.MOTIFS.get(motif, motif), D.REGIONS[region]))
        detail.append("%s → %s" % (region, motif))
    return fragment_parts, detail, lines


def generate(values):
    values = dict(DEFAULT_SELECTION, **(values or {}))
    seed = int(values.get("seed") or values.get("种子") or 0)
    rng = random.Random(seed)
    notes = {}

    # 「模板」也可以随机：从内置方案里抽一个（不抽「自定义」）
    if values.get("模板") == D.RANDOM:
        pool = [k for k in D.PRESETS if k != D.CUSTOM]
        values["模板"] = rng.choice(pool)
        notes["模板"] = values["模板"]

    preset_name, merged, extra, preset_note = _preset_merge(values)
    # 记下哪些字段是「随机」（后面判断随机出来的次要场景组用）
    was_random = {f for f, v in merged.items() if v == D.RANDOM}
    # 其余所有「随机」项在这里一次性落成具体取值（同 seed 同结果）
    _resolve_random(merged, rng, notes)

    def pick(field, mapping):
        return _pick(mapping, merged.get(field, D.UNSET), rng, notes, field)

    def picked(field, mapping):
        """把随机命中回写到取值表，参数说明里显示实际抽到什么。"""
        label = merged.get(field, D.UNSET)
        if label == D.RANDOM:
            pool = _random_pool(mapping)
            if pool:
                chosen = rng.choice(pool)
                notes[field] = chosen
                return mapping[chosen], chosen
        return mapping.get(label, ""), label

    # ---- 主题 / 人物 / 装扮 ----
    school, school_label = picked("国风流派", D.SCHOOLS)
    photo_style, photo_label = picked("摄影风格", D.PHOTO_STYLES)
    carrier = D.CARRIERS.get(merged.get("载体", "人体国画"), "")
    subject = D.SUBJECTS.get(merged.get("人物", ""), "")
    tone = D.TONES.get(merged.get("笔画气质", ""), "")

    person_parts = [
        subject,
        D.ETHNICITY.get(merged.get("人种", D.UNSET), ""),
        D.AGE_RANGES.get(merged.get("年龄", D.UNSET), ""),
        D.BODY_TYPES.get(merged.get("身材", D.UNSET), ""),
        D.SKIN_TONES.get(merged.get("肤色", D.UNSET), ""),
        tone,
        D.EXPRESSIONS.get(merged.get("表情", D.UNSET), ""),
        D.HAIRSTYLES.get(merged.get("发式", D.UNSET), ""),
        D.HAIR_ORNAMENTS.get(merged.get("发饰", D.UNSET), ""),
        D.MAKEUPS.get(merged.get("妆容", D.UNSET), ""),
        D.EYE_MAKEUPS.get(merged.get("眼妆", D.UNSET), ""),
        D.LIP_COLORS.get(merged.get("唇色", D.UNSET), ""),
    ]

    wardrobe_parts = [
        D.WARDROBE.get(merged.get("服饰", D.UNSET), ""),
        D.FABRICS.get(merged.get("衣料", D.UNSET), ""),
        D.WEAR_STATES.get(merged.get("穿衣状态", D.UNSET), ""),
        D.ACCESSORIES.get(merged.get("配饰", D.UNSET), ""),
        D.BRAS.get(merged.get("胸罩", D.UNSET), ""),
        D.PANTS.get(merged.get("内裤", D.UNSET), ""),
        D.SHOES.get(merged.get("鞋类", D.UNSET), ""),
    ]

    pose_parts = [
        D.POSES.get(merged.get("姿势", D.UNSET), ""),
        D.GUOFENG_POSES.get(merged.get("国风身段", D.UNSET), ""),
        D.POSES_FITNESS.get(merged.get("健身姿势", D.UNSET), ""),
        D.POSES_GYMNASTICS.get(merged.get("体操姿势", D.UNSET), ""),
        D.POSES_SPLIT.get(merged.get("一字马姿势", D.UNSET), ""),
        D.HAND_POSES.get(merged.get("手势", D.UNSET), ""),
        D.PROPS.get(merged.get("道具", D.UNSET), ""),
        D.GAZE.get(merged.get("视线方向", D.UNSET), ""),
        D.EMOTION_STANCE.get(merged.get("情绪姿态", D.UNSET), ""),
        D.BODY_AXIS.get(merged.get("身体轴线", D.UNSET), ""),
    ]

    # 姿势库与国风身段是两套语汇，同选容易打架
    stance_note = ""
    if merged.get("国风身段") not in _SKIP and any(
            merged.get(f) not in _SKIP for f in ("健身姿势", "体操姿势", "一字马姿势", "融合姿势")):
        stance_note = ("提示：「国风身段」是古装身法，「健身 / 体操 / 一字马 / 融合」是现代体式，"
                       "同时选会让姿态互相拉锯；建议只留一类。")

    # ---- 场景（国风 / 现代 各自独立，互不吞并）----
    scene_map = {
        "国风室内": D.GUOFENG_INDOOR,
        "国风室外": D.GUOFENG_OUTDOOR,
        "国风半室外": D.GUOFENG_SEMI,
        "现代室内": D.MODERN_INDOOR,
        "现代室外": D.MODERN_OUTDOOR,
    }
    scene_parts, scene_detail, scene_notes = [], [], []
    # 「场景类型」定到某一组时，把随机出来的其它组丢掉，避免室内外混场景；
    # 用户手选的组（不是随机来的）照旧保留，并在参数说明里提示冲突。
    SCENE_GROUPS = ("国风室内", "国风室外", "国风半室外", "现代室内", "现代室外")
    scene_type_label = merged.get("场景类型", D.UNSET)
    if scene_type_label in SCENE_GROUPS:
        for group in SCENE_GROUPS:
            if group != scene_type_label and group in was_random:
                merged[group] = D.UNSET
                notes.pop(group, None)
    for field, mapping in scene_map.items():
        text, label = picked(field, mapping)
        if text:
            scene_parts.append(text)
            scene_detail.append("%s：%s" % (field, label))
    if any(k.startswith("国风室内") or k.startswith("现代室内") for k in scene_detail) and \
            any(k.startswith("国风室外") or k.startswith("现代室外") for k in scene_detail):
        scene_notes.append("提示：同时选了「室内」和「室外」场景，模型容易把两个空间搅在一起；"
                           "建议只留一组，或把「场景类型」定到主场景。")
    scene_type = merged.get("场景类型", D.UNSET)
    if scene_type not in _SKIP:
        # 场景类型只负责「该抽哪一组」，不直接进提示词；但只要选了，就把对应那组补上
        wanted = {
            "国风室内": D.GUOFENG_INDOOR,
            "国风室外": D.GUOFENG_OUTDOOR,
            "国风半室外": D.GUOFENG_SEMI,
            "现代室内": D.MODERN_INDOOR,
            "现代室外": D.MODERN_OUTDOOR,
        }.get(scene_type)
        if wanted and not any(scene_parts):
            label = rng.choice(_random_pool(wanted))
            scene_parts.append(wanted[label])
            scene_detail.append("%s：%s（按场景类型随机）" % (scene_type, label))

    scene_parts.extend([
        D.SEASONS.get(merged.get("季节", D.UNSET), ""),
        D.TIMES.get(merged.get("时间", D.UNSET), ""),
        D.WEATHERS.get(merged.get("天气", D.UNSET), ""),
        D.ENV_ELEMENTS.get(merged.get("环境元素", D.UNSET), ""),
        D.FOREGROUNDS.get(merged.get("前景遮挡", D.UNSET), ""),
        D.BACKGROUNDS.get(merged.get("背景处理", D.UNSET), ""),
    ])

    # ---- 氛围感觉（独立分组：主氛围 + 副氛围 + 质感 + 光线氛围）----
    mood_main, mood_main_label = picked("氛围感觉", D.MOODS)
    mood_second, mood_second_label = picked("氛围辅", D.MOODS)
    mood_parts = [
        mood_main,
        mood_second,
        D.IMAGE_TEXTURES.get(merged.get("影像质感", D.UNSET), ""),
        D.LIGHT_MOODS.get(merged.get("光线氛围", D.UNSET), ""),
        D.CAMERA_LIGHTS.get(merged.get("打光", D.UNSET), ""),
        D.WHITE_BALANCE.get(merged.get("色温", D.UNSET), ""),
        D.CONTRASTS.get(merged.get("画面对比", D.UNSET), ""),
        D.GRAINS.get(merged.get("颗粒质感", D.UNSET), ""),
    ]

    # ---- 情趣场景（特选档）----
    sensual_on = merged.get("情趣开关", "关闭") == "开启"
    sensual_parts, sensual_labels = [], []
    if sensual_on:
        # 开关随机落到「开启」、或地点留在「不指定」时，按 seed 补一个具体地点
        if merged.get("情趣场景") in _SKIP:
            pick = rng.choice(_pool_from_map(D.SENSUAL_SCENES))
            merged["情趣场景"] = pick
            notes["情趣场景"] = pick
        for field, mapping in (("情趣场景", D.SENSUAL_SCENES),
                               ("情趣氛围", D.SENSUAL_MOODS),
                               ("情趣光线", D.SENSUAL_LIGHTS)):
            text, label = picked(field, mapping)
            if text:
                sensual_parts.append(text)
                sensual_labels.append(label)
        level = merged.get("情趣强度", "中等")
        sensual_parts.append(D.SENSUAL_LEVELS.get(level, ""))
        sensual_parts.append(D.PRIVACY.get(merged.get("私密感", D.UNSET), ""))
        sensual_parts.append(D.FABRIC_FEELS.get(merged.get("布料氛围", D.UNSET), ""))
        sensual_parts.append(D.SENSUAL_PROPS.get(merged.get("情趣道具", "无"), ""))

    # ---- 融合姿势（体式 × 插入方式）：插入方式只在情趣开启时拼上 ----
    fusion_note = ""
    fusion_label = merged.get("融合姿势", D.UNSET)
    if fusion_label == D.RANDOM:
        fusion_label = rng.choice(list(D.POSES_FUSION))
        merged["融合姿势"] = fusion_label
        notes["融合姿势"] = fusion_label
    if fusion_label not in _SKIP:
        pose_en, act_en = D.POSES_FUSION.get(fusion_label, ("", ""))
        if sensual_on:
            pose_parts.append("%s, %s" % (pose_en, act_en))
        else:
            pose_parts.append(pose_en)
            fusion_note = ("提示：「融合姿势」的后半段（插入方式）只在「情趣开关=开启」时拼进提示词；"
                           "当前只用体式「%s」。" % fusion_label.split("·")[0])

    # ---- 出图类型：彩绘 / 写真（两者完全隔离，写真不带任何彩绘内容）----
    photo_mode = merged.get("出图类型", "彩绘") == "写真"
    ignored_labels = []
    if photo_mode:
        # 先把被隔离掉的彩绘项记下来（参数说明里给用户看）
        for field in D.PHOTO_IGNORED_FIELDS:
            value = merged.get(field)
            if isinstance(value, int) or value in _SKIP or value is None:
                continue
            ignored_labels.append("%s=%s" % (field, value))
        for region in D.REGION_NAMES:
            value = merged.get(REGION_FIELD % region)
            if value in ("关闭", "", None):
                continue
            ignored_labels.append("彩绘种类-%s=%s" % (region, value))
        # 再把彩绘相关下拉全部静音：后面的彩绘构建自然产出空片段
        for field in ("面积", "排布", "配色", "技法", "构图", "留白", "金饰", "文字",
                      "国风题材", "道教图式", "瑞兽灵禽", "植物仙草", "暗八仙",
                      "仙境典故", "衣冠纹样"):
            merged[field] = D.UNSET
        merged["发光效果"] = "关闭"
        merged["覆盖形式"] = "分部位"
        merged["生成模式"] = "逐部位手选"
        for region in D.REGION_NAMES:
            merged[REGION_FIELD % region] = "关闭"

    # ---- 彩绘（部位 × 图案 + 题材层）----
    fragment_parts, paint_detail, paint_notes = _resolve_paint(values, merged, rng, notes)
    motif_tail = [
        D.SIZES.get(merged.get("面积", "中面积"), ""),
        D.LAYOUTS.get(merged.get("排布", "顺肌理走"), ""),
        D.PALETTES.get(merged.get("配色", D.UNSET), ""),
        D.TECHNIQUES.get(merged.get("技法", D.UNSET), ""),
    ]
    if merged.get("发光效果") == "开启":
        motif_tail.append("fluorescent pigment that glows under UV light")

    theme_parts, theme_notes = [], []
    for field, mapping in (("国风题材", D.GUOFENG_THEMES),
                           ("道教图式", D.TAOIST_SYMBOLS),
                           ("瑞兽灵禽", D.BEASTS),
                           ("植物仙草", D.HERBS),
                           ("暗八仙", D.TREASURES),
                           ("仙境典故", D.LEGENDS),
                           ("衣冠纹样", D.COSTUMES)):
        label = merged.get(field, D.UNSET)
        if label in _SKIP:
            continue
        if label == D.RANDOM:
            pool = _random_pool(mapping)
            if not pool:
                continue
            label = rng.choice(pool)
            notes[field] = label
        merged[field] = label
        phrase, note = mapping.get(label, ("", ""))
        theme_parts.append(phrase)
        if note:
            theme_notes.append("· %s（%s）：%s" % (field, label, note))

    # ---- 构图 / 摄影 ----
    frame_label = merged.get("构图尺寸", "跟随预设")
    frame_text, frame_size = D.FRAMES.get(frame_label, ("", None))
    compose_parts = [
        D.COMPOSITIONS.get(merged.get("构图", D.UNSET), ""),
        D.WHITESPACE.get(merged.get("留白", D.UNSET), ""),
        D.GOLD.get(merged.get("金饰", D.UNSET), ""),
        D.TEXTS.get(merged.get("文字", D.UNSET), ""),
        D.JOINTS.get(merged.get("关节处理", D.UNSET), ""),
        D.CAMERA_ANGLES.get(merged.get("机位", D.UNSET), ""),
        D.ANGLES.get(merged.get("角度", D.UNSET), ""),
        D.LENSES.get(merged.get("镜头", D.UNSET), ""),
        D.VIEWS.get(merged.get("视角", D.UNSET), ""),
        frame_text,
    ]

    extra_text = (values.get("附加描述") or "").strip()
    quality_on = merged.get("画质词", "开启") == "开启"
    if photo_mode:
        quality = D.PHOTO_QUALITY_TAIL if quality_on else ""
        head = ["photograph of a real person, clean bare skin, natural complexion"]
    else:
        quality = D.QUALITY_TAIL if quality_on else ""
        head = [
            carrier,
            "body painting, adult model, painted directly on bare skin",
            school,
            "a living body as the canvas",
        ]

    # ---- 拼装（写真模式：彩绘片段留空，只有彩绘模式才带图案）----
    fragment = "" if photo_mode else _clean(fragment_parts)
    positive = _clean(head + [
        photo_style,
    ] + person_parts + [
        "",
    ] + wardrobe_parts + [
        "",
    ] + pose_parts + [
        "",
    ] + scene_parts + [
        "",
    ] + mood_parts + [
        "",
    ] + sensual_parts + [
        "",
    ] + fragment_parts + motif_tail + theme_parts + [
        "",
    ] + compose_parts + [
        extra if not photo_mode else "",
        extra_text,
        quality,
    ])

    # ---- 负向 ----
    if photo_mode:
        negative_parts = [D.PHOTO_NEGATIVE_BASE]
    else:
        negative_parts = [D.NEGATIVE_BASE]
        blocked = D.NEGATIVE_BY_CARRIER.get(merged.get("载体"))
        if blocked:
            negative_parts.append(blocked)
        if merged.get("文字") == "不生成文字":
            negative_parts.append("text, letters, calligraphy, signature, watermark")
        if merged.get("金饰") == "不点金":
            negative_parts.append("gold, metallic sheen, glitter")
    if sensual_on:
        negative_parts.append(D.NEGATIVE_SENSUAL_GUARD)
        negative_parts.append("ugly anatomy, extra limbs, cropped hands")
    elif merged.get("艺术向保护", "开启") == "开启":
        negative_parts.append(D.NEGATIVE_ART_GUARD)
    negative = _clean(negative_parts)

    # ---- 参数说明 ----
    lines = ["【国风人体彩绘 · Studio】方案：%s" % preset_name]
    if preset_note:
        lines.append("方案要点：%s" % preset_note)
    if photo_mode:
        lines.append("出图类型：写真（与彩绘完全隔离）｜摄影风格：%s" % (
            photo_label if photo_label not in _SKIP else "随机"))
        lines.append("部位 × 图案：不参与（写真模式，彩绘片段输出留空）")
        if ignored_labels:
            lines.append("已隔离的彩绘项：%s" % "，".join(ignored_labels))
        lines.append(D.PHOTO_MODE_NOTE)
    else:
        lines.append("流派：%s｜载体：%s｜生成模式：%s" % (
            school_label if school_label not in _SKIP else "未指定",
            merged.get("载体", D.UNSET),
            merged.get("生成模式", "自动随机部位")))
        lines.append("部位 × 图案：%s" % ("；".join(paint_detail) if paint_detail else "未指定"))
        if paint_notes:
            lines.extend(paint_notes)
        if theme_parts:
            lines.append("题材层：%s" % " / ".join(
                merged.get(f) for f in ("国风题材", "道教图式", "瑞兽灵禽", "植物仙草",
                                        "暗八仙", "仙境典故", "衣冠纹样")
                if merged.get(f) not in _SKIP and merged.get(f) is not None))
        lines.append("配色：%s｜技法：%s｜面积：%s｜排布：%s" % (
            merged.get("配色", D.UNSET), merged.get("技法", D.UNSET),
            merged.get("面积", D.UNSET), merged.get("排布", D.UNSET)))
    pose_labels = [merged.get(f) for f in ("姿势", "国风身段", "健身姿势", "体操姿势",
                                          "一字马姿势", "融合姿势")
                   if merged.get(f) not in _SKIP]
    if pose_labels:
        lines.append("动作身段：%s" % " / ".join(pose_labels))
    for extra_note in (stance_note, fusion_note):
        if extra_note:
            lines.append(extra_note)
    lines.append("场景：%s" % ("；".join(scene_detail) if scene_detail else "未指定"))
    lines.extend(scene_notes)
    lines.append("氛围感觉：%s%s" % (
        mood_main_label if mood_main_label not in _SKIP else "未指定",
        ("＋" + mood_second_label) if mood_second_label not in _SKIP else ""))
    if sensual_on:
        lines.append("情趣场景（特选）：%s" % ("｜".join(sensual_labels) if sensual_labels
                                       else "未选定地点"))
        lines.append("情趣档位：%s｜艺术向保护：已自动降级（只保留「不露骨」负向）" %
                     merged.get("情趣强度", "中等"))
    else:
        lines.append("情趣场景（特选）：关闭｜艺术向保护：%s" % merged.get("艺术向保护", "开启"))
        if merged.get("艺术向保护", "开启") == "关闭":
            lines.append("提示：情趣场景关闭 + 艺术向保护关闭 → 负向只剩基础词与载体专属词，尺度由你自己控。")
    lines.append("拍摄：%s / %s / %s / %s" % (
        merged.get("光线氛围", D.UNSET), merged.get("镜头", D.UNSET),
        merged.get("色温", D.UNSET), merged.get("机位", D.UNSET)))
    if frame_size:
        lines.append("画幅：%s（建议像素 %s，尺寸节点自行填）" % (frame_label, frame_size))
    lines.append("细节密度：%s/10｜出图类型：%s｜留白：%s" % (
        merged.get("细节密度", 6),
        "写真（隔离彩绘）" if photo_mode else merged.get("出图类型", "彩绘"),
        "不参与（写真）" if photo_mode else merged.get("留白", D.UNSET)))
    if extra_text and _has_cjk(extra_text):
        lines.append("提示：附加描述含中文，多数模型英文更稳；可改写为英文后再用。")
    if merged.get("合规确认") == "未确认":
        lines.append("⚠ 合规：尚未确认成年人 + 肖像/拍摄授权，发布前必须补齐。")
    else:
        lines.append("合规：已确认成年人 + 肖像/拍摄授权。")
    lines.append("种子：%d（「随机」项与「随机图案」都由它决定，固定即复现）" % seed)
    if notes:
        lines.append("随机命中：%s" % "，".join("%s=%s" % (k, v) for k, v in notes.items()))

    info = "\n".join([line for line in lines if line])
    return positive, fragment, negative, info


build_prompt = generate