# -*- coding: utf-8 -*-
"""国风人体彩绘 · Studio —— 控件 schema 与面板布局（唯一数据源）

节点 INPUT_TYPES、提示词构建的默认值、前端面板（web/guofeng_spec.js）都从这里出，
选项顺序永远一致：下拉里看到的顺序 = 后端收到的顺序 = 面板渲染顺序。
"""

from collections import OrderedDict

try:  # ComfyUI 包内加载
    from . import guofeng_studio_data as D
    from .builder import DEFAULT_SELECTION
except ImportError:  # 离线测试 / 直接运行
    import guofeng_studio_data as D
    from builder import DEFAULT_SELECTION

GRID_COLUMNS = 4
REGION_FIELD = "彩绘种类-%s"

FIELDS = OrderedDict()


def _add(name, spec):
    FIELDS[name] = spec


def _combo(name, options, label=None):
    _add(name, {"type": "combo", "label": label or name, "options": list(options)})


def _int(name, default, low, high, label=None):
    _add(name, {"type": "int", "label": label or name, "default": default,
                "min": low, "max": high})


def _opts(head, mapping, tail=()):
    """[头部控制项] + 映射的键 + [尾部控制项]，并保证顺序与原表一致。"""
    out = list(head)
    for key in mapping:
        if key not in out:
            out.append(key)
    for key in tail:
        out.append(key)
    return out


RAND, UNSET = D.RANDOM, D.UNSET

# ---------------------------------------------------------------------------
# 一、主题 · 风格
# ---------------------------------------------------------------------------
_combo("生成模式", ["自动随机部位", "逐部位手选", UNSET])
_int("随机部位数", 4, 1, len(D.RANDOM_REGIONS))
_combo("国风流派", _opts([RAND], D.SCHOOLS))
_combo("摄影风格", _opts([RAND, UNSET], D.PHOTO_STYLES))
_combo("配色", _opts([RAND], D.PALETTES))
_combo("技法", _opts([RAND], D.TECHNIQUES))
_combo("面积", _opts([RAND], D.SIZES))
_combo("排布", _opts([RAND], D.LAYOUTS))

# ---------------------------------------------------------------------------
# 二、人物 · MODEL
# ---------------------------------------------------------------------------
_combo("人物", list(D.SUBJECTS))
_combo("人种", _opts([RAND], D.ETHNICITY))
_combo("年龄", list(D.AGE_RANGES))
_combo("身材", _opts([UNSET, RAND], {k: v for k, v in D.BODY_TYPES.items() if k != UNSET}))
_combo("肤色", _opts([UNSET, RAND], {k: v for k, v in D.SKIN_TONES.items() if k != UNSET}))
_combo("视角", _opts([RAND], D.VIEWS))
_combo("表情", _opts([RAND, UNSET], {k: v for k, v in D.EXPRESSIONS.items() if k != UNSET}))
_combo("笔画气质", list(D.TONES))
_combo("发式", _opts([RAND, UNSET], {k: v for k, v in D.HAIRSTYLES.items() if k != UNSET}))
_combo("发饰", _opts([RAND, UNSET], {k: v for k, v in D.HAIR_ORNAMENTS.items() if k != UNSET}))
_combo("妆容", _opts([RAND, UNSET], {k: v for k, v in D.MAKEUPS.items() if k != UNSET}))
_combo("眼妆", _opts([RAND, UNSET], {k: v for k, v in D.EYE_MAKEUPS.items() if k != UNSET}))
_combo("唇色", _opts([RAND, UNSET], {k: v for k, v in D.LIP_COLORS.items() if k != UNSET}))
_combo("视线方向", _opts([UNSET], {k: v for k, v in D.GAZE.items() if k != UNSET}))
_combo("情绪姿态", _opts([UNSET], {k: v for k, v in D.EMOTION_STANCE.items() if k != UNSET}))
_combo("身体轴线", _opts([UNSET], {k: v for k, v in D.BODY_AXIS.items() if k != UNSET}))

# ---------------------------------------------------------------------------
# 三、装扮 · WARDROBE
# ---------------------------------------------------------------------------
_combo("服饰", _opts([RAND], D.WARDROBE))
_combo("鞋类", _opts([RAND], D.SHOES))
_combo("胸罩", _opts(["无", RAND], {k: v for k, v in D.BRAS.items() if k != "无"}))
_combo("内裤", _opts(["无", RAND], {k: v for k, v in D.PANTS.items() if k != "无"}))
_combo("配饰", _opts([UNSET, "无", RAND], {k: v for k, v in D.ACCESSORIES.items()
                                        if k not in (UNSET, "无")}))
_combo("衣料", _opts([UNSET, RAND], {k: v for k, v in D.FABRICS.items() if k != UNSET}))
_combo("穿衣状态", _opts([UNSET], {k: v for k, v in D.WEAR_STATES.items() if k != UNSET}))

# ---------------------------------------------------------------------------
# 四、动作 · 身段
# ---------------------------------------------------------------------------
_combo("姿势", _opts([RAND], D.POSES))
_combo("国风身段", _opts([RAND, UNSET], {k: v for k, v in D.GUOFENG_POSES.items() if k != UNSET}))
_combo("手势", _opts([UNSET, RAND], {k: v for k, v in D.HAND_POSES.items() if k != UNSET}))
_combo("道具", _opts(["无", RAND], {k: v for k, v in D.PROPS.items() if k not in ("无", UNSET)}))

# 四份姿势清单各自单独成一个下拉（都带「不指定 / 随机」）
_combo("健身姿势", [UNSET] + list(D.POSES_FITNESS))
_combo("体操姿势", [UNSET] + list(D.POSES_GYMNASTICS))
_combo("一字马姿势", [UNSET] + list(D.POSES_SPLIT))
_combo("融合姿势", [UNSET] + list(D.POSES_FUSION))

# ---------------------------------------------------------------------------
# 五、国风 · 场景 ／ 六、氛围感觉 · MOOD ／ 七、情趣场景 · SENSUAL
# ---------------------------------------------------------------------------
_combo("场景类型", list(D.SCENE_TYPES))
_combo("国风室内", _opts([RAND, UNSET], {k: v for k, v in D.GUOFENG_INDOOR.items()}))
_combo("国风室外", _opts([RAND, UNSET], {k: v for k, v in D.GUOFENG_OUTDOOR.items()}))
_combo("国风半室外", _opts([RAND, UNSET], {k: v for k, v in D.GUOFENG_SEMI.items()}))
_combo("现代室内", _opts([RAND, UNSET], {k: v for k, v in D.MODERN_INDOOR.items()}))
_combo("现代室外", _opts([RAND, UNSET], {k: v for k, v in D.MODERN_OUTDOOR.items()}))
_combo("时间", list(D.TIMES))
_combo("季节", list(D.SEASONS))
_combo("天气", list(D.WEATHERS))
_combo("环境元素", _opts([UNSET, "无"], {k: v for k, v in D.ENV_ELEMENTS.items()
                                     if k not in (UNSET, "无")}))
_combo("前景遮挡", _opts([UNSET, "无"], {k: v for k, v in D.FOREGROUNDS.items()
                                     if k not in (UNSET, "无")}))
_combo("背景处理", _opts([UNSET], {k: v for k, v in D.BACKGROUNDS.items() if k != UNSET}))

_combo("氛围感觉", _opts([RAND, UNSET], {k: v for k, v in D.MOODS.items()}))
_combo("氛围辅", _opts([UNSET, RAND], {k: v for k, v in D.MOODS.items()}))
_combo("影像质感", _opts([UNSET], {k: v for k, v in D.IMAGE_TEXTURES.items() if k != UNSET}))
_combo("光线氛围", _opts([UNSET, RAND], {k: v for k, v in D.LIGHT_MOODS.items() if k != UNSET}))
_combo("色温", _opts([UNSET], {k: v for k, v in D.WHITE_BALANCE.items() if k != UNSET}))
_combo("打光", list(D.CAMERA_LIGHTS))
_combo("画面对比", _opts([UNSET], {k: v for k, v in D.CONTRASTS.items() if k != UNSET}))
_combo("颗粒质感", _opts([UNSET], {k: v for k, v in D.GRAINS.items() if k != UNSET}))

_combo("情趣开关", ["关闭", "开启"])
_combo("情趣场景", _opts([UNSET, RAND], {k: v for k, v in D.SENSUAL_SCENES.items()}))
_combo("情趣氛围", _opts([UNSET, RAND], {k: v for k, v in D.SENSUAL_MOODS.items() if k != UNSET}))
_combo("情趣光线", _opts([UNSET], {k: v for k, v in D.SENSUAL_LIGHTS.items() if k != UNSET}))
_combo("情趣强度", list(D.SENSUAL_LEVELS))
_combo("情趣道具", _opts(["无"], {k: v for k, v in D.SENSUAL_PROPS.items()
                                if k not in ("无", UNSET)}))
_combo("私密感", _opts([UNSET], {k: v for k, v in D.PRIVACY.items() if k != UNSET}))
_combo("布料氛围", _opts([UNSET], {k: v for k, v in D.FABRIC_FEELS.items() if k != UNSET}))

# ---------------------------------------------------------------------------
# 八、彩绘种类 · BODY / PAINT（16 个部位，每格 4 列）
# ---------------------------------------------------------------------------
_combo("载体", list(D.CARRIERS))
_combo("覆盖形式", ["分部位", "面部重点", "上半身", "全身"])
_combo("发光效果", ["关闭", "开启", RAND])
_combo("出图类型", list(D.OUTPUT_TYPES))

for _region in D.REGION_NAMES:
    _combo(REGION_FIELD % _region, ["关闭", D.RANDOM_PATTERN] + D.MOTIF_NAMES)

# ---------------------------------------------------------------------------
# 九、国风题材 · 纹样
# ---------------------------------------------------------------------------
_combo("国风题材", _opts([UNSET, RAND], {k: v for k, v in D.GUOFENG_THEMES.items()}))
_combo("道教图式", _opts([UNSET, RAND], {k: v for k, v in D.TAOIST_SYMBOLS.items()}))
_combo("瑞兽灵禽", _opts([UNSET, RAND], {k: v for k, v in D.BEASTS.items()}))
_combo("植物仙草", _opts([UNSET, RAND], {k: v for k, v in D.HERBS.items()}))
_combo("暗八仙", _opts([UNSET, RAND], {k: v for k, v in D.TREASURES.items()}))
_combo("仙境典故", _opts([UNSET, RAND], {k: v for k, v in D.LEGENDS.items()}))
_combo("衣冠纹样", _opts([UNSET, RAND], {k: v for k, v in D.COSTUMES.items()}))

# ---------------------------------------------------------------------------
# 十、构图 · 摄影
# ---------------------------------------------------------------------------
_combo("构图", _opts([UNSET, RAND], {k: v for k, v in D.COMPOSITIONS.items() if k != UNSET}))
_combo("留白", list(D.WHITESPACE))
_combo("金饰", list(D.GOLD))
_combo("文字", list(D.TEXTS))
_combo("机位", _opts([UNSET], {k: v for k, v in D.CAMERA_ANGLES.items() if k != UNSET}))
_combo("角度", _opts([UNSET], {k: v for k, v in D.ANGLES.items() if k != UNSET}))
_combo("镜头", _opts([UNSET], {k: v for k, v in D.LENSES.items() if k != UNSET}))
_combo("构图尺寸", list(D.FRAMES))

# ---------------------------------------------------------------------------
# 十一、其他参数
# ---------------------------------------------------------------------------
_combo("艺术向保护", ["开启", "关闭"])
_combo("画质词", ["开启", "关闭"])
_int("细节密度", 6, 1, 10)
_combo("关节处理", _opts([UNSET], {k: v for k, v in D.JOINTS.items() if k != UNSET}))
_combo("合规确认", list(D.COMPLIANCE))
_add("seed", {"type": "seed", "label": "采样种子", "default": 0})
_add("附加描述", {"type": "text", "label": "附加描述", "default": ""})

# 预设：一键方案（只覆盖没动过的字段）
_add("模板", {"type": "combo", "label": "模板 · 一键方案",
              "options": [D.CUSTOM] + [k for k in D.PRESETS if k != D.CUSTOM]})

# 每个下拉都补一个「随机」：随机结果由 seed 决定，同参数同种子可复现。
# 彩绘种类已有「随机图案」，不再重复加；数值/文本控件不是选项，不参与。
for _name, _spec in FIELDS.items():
    if _spec["type"] != "combo":
        continue
    if D.RANDOM in _spec["options"] or D.RANDOM_PATTERN in _spec["options"]:
        continue
    _spec["options"].insert(1, D.RANDOM)

# 只给前端面板用的字段（映射到 ComfyUI 为 seed 追加的 control_after_generate）
FRONTEND_FIELDS = OrderedDict([
    ("种子模式", {
        "type": "combo",
        "label": "种子模式",
        "widget": "control_after_generate",
        "options": ["随机", "固定", "递增", "递减"],
        "values": {"随机": "randomize", "固定": "fixed", "递增": "increment", "递减": "decrement"},
    }),
])

# ---------------------------------------------------------------------------
# 面板分组布局：rows 里每格是 (字段名, 占几列)，整体 4 列网格
# ---------------------------------------------------------------------------
PAINT_FIELDS = [REGION_FIELD % r for r in D.REGION_NAMES]


def _paint_rows():
    """16 个部位 = 4 行 × 4 列；不足一行时把空列摊给靠前的格子。"""
    rows = []
    for start in range(0, len(PAINT_FIELDS), GRID_COLUMNS):
        chunk = [(name, 1) for name in PAINT_FIELDS[start:start + GRID_COLUMNS]]
        spare = GRID_COLUMNS - len(chunk)
        if spare:
            chunk = [(name, span + (1 if index < spare else 0))
                     for index, (name, span) in enumerate(chunk)]
        rows.append(chunk)
    return rows


SECTIONS = [
    {"id": "theme", "title": "主题 · 风格", "rows": [
        [("模板", 1), ("生成模式", 1), ("随机部位数", 1), ("国风流派", 1)],
        [("摄影风格", 1), ("配色", 1), ("技法", 1), ("构图", 1)],
    ]},
    {"id": "model", "title": "人物 · MODEL", "rows": [
        [("人物", 1), ("人种", 1), ("年龄", 1), ("身材", 1)],
        [("肤色", 1), ("视角", 1), ("表情", 1), ("笔画气质", 1)],
        [("发式", 1), ("发饰", 1), ("妆容", 1), ("眼妆", 1)],
        [("唇色", 1), ("视线方向", 1), ("情绪姿态", 1), ("身体轴线", 1)],
    ]},
    {"id": "wardrobe", "title": "装扮 · WARDROBE", "rows": [
        [("服饰", 1), ("鞋类", 1), ("胸罩", 1), ("内裤", 1)],
        [("配饰", 1), ("衣料", 1), ("穿衣状态", 2)],
    ]},
    {"id": "pose", "title": "动作 · 身段", "rows": [
        [("姿势", 1), ("国风身段", 1), ("手势", 1), ("道具", 1)],
        [("健身姿势", 1), ("体操姿势", 1), ("一字马姿势", 1), ("融合姿势", 1)],
    ]},
    {"id": "scene", "title": "国风 · 场景 SCENE", "rows": [
        [("场景类型", 1), ("国风室内", 1), ("国风室外", 1), ("国风半室外", 1)],
        [("现代室内", 1), ("现代室外", 1), ("时间", 1), ("季节", 1)],
        [("天气", 1), ("环境元素", 1), ("前景遮挡", 1), ("背景处理", 1)],
    ]},
    {"id": "mood", "title": "氛围感觉 · MOOD", "rows": [
        [("氛围感觉", 1), ("氛围辅", 1), ("影像质感", 1), ("光线氛围", 1)],
        [("色温", 1), ("打光", 1), ("画面对比", 1), ("颗粒质感", 1)],
    ]},
    {"id": "sensual", "title": "情趣场景 · SENSUAL（特选）", "collapsed": True, "rows": [
        [("情趣开关", 1), ("情趣场景", 1), ("情趣氛围", 1), ("情趣光线", 1)],
        [("情趣强度", 1), ("情趣道具", 1), ("私密感", 1), ("布料氛围", 1)],
    ]},
    {"id": "paint", "title": "彩绘种类 · BODY / PAINT", "rows": _paint_rows() + [
        [("面积", 2), ("排布", 2)],
        [("载体", 1), ("覆盖形式", 1), ("发光效果", 1), ("出图类型", 1)],
    ]},
    {"id": "theme_layer", "title": "国风题材 · 纹样", "rows": [
        [("国风题材", 1), ("道教图式", 1), ("瑞兽灵禽", 1), ("植物仙草", 1)],
        [("暗八仙", 1), ("仙境典故", 1), ("衣冠纹样", 2)],
    ]},
    {"id": "camera", "title": "构图 · 摄影", "rows": [
        [("留白", 1), ("金饰", 1), ("文字", 1), ("机位", 1)],
        [("角度", 1), ("镜头", 1), ("构图尺寸", 1), ("关节处理", 1)],
    ]},
    {"id": "extra", "title": "其他参数", "collapsed": True, "rows": [
        [("艺术向保护", 1), ("画质词", 1), ("细节密度", 1), ("种子模式", 1)],
        [("合规确认", 1), ("seed", 1), ("附加描述", 2)],
    ]},
]

# 新节点落地时的初始值（前端 onNodeCreated 套用；比下拉第一项好用）
INITIAL_OVERRIDES = {k: v for k, v in DEFAULT_SELECTION.items()
                     if k in FIELDS and k not in ("模板", "附加描述")}
INITIAL_OVERRIDES.setdefault("模板", D.CUSTOM)


def widget_schema():
    """ComfyUI INPUT_TYPES()['required']（顺序 = 节点 ID 顺序 = 面板顺序）。"""
    req = OrderedDict()
    for name, spec in FIELDS.items():
        kind = spec["type"]
        if kind == "combo":
            req[name] = (list(spec["options"]),)
        elif kind == "int":
            req[name] = ("INT", {"default": spec["default"], "min": spec["min"],
                                 "max": spec["max"], "step": 1})
        elif kind == "seed":
            req[name] = ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF,
                                 "control_after_generate": True})
        elif kind == "text":
            req[name] = ("STRING", {"default": spec.get("default", ""), "multiline": True,
                                    "dynamicPrompts": False})
        else:  # pragma: no cover
            raise ValueError("未知控件类型: %r" % kind)
    return req


def defaults():
    """字段默认值 = ComfyUI 控件默认值（含新节点初始值）。"""
    out = OrderedDict()
    for name, spec in FIELDS.items():
        if spec["type"] == "combo":
            out[name] = spec["options"][0]
        elif spec["type"] in ("int", "seed"):
            out[name] = spec["default"]
        else:
            out[name] = spec.get("default", "")
    out.update(INITIAL_OVERRIDES)
    return out


def web_spec():
    """给前端面板用的结构（生成 web/guofeng_spec.js）。"""
    fields = OrderedDict()
    for name, spec in FIELDS.items():
        entry = {"type": spec["type"], "label": spec["label"]}
        if spec["type"] == "combo":
            entry["options"] = list(spec["options"])
        if spec["type"] == "int":
            entry["min"] = spec["min"]
            entry["max"] = spec["max"]
            entry["default"] = spec["default"]
        if spec["type"] == "seed":
            entry["default"] = spec["default"]
        if spec["type"] == "text":
            entry["default"] = spec.get("default", "")
        fields[name] = entry
    frontend = OrderedDict((name, dict(spec)) for name, spec in FRONTEND_FIELDS.items())
    return {
        "fields": fields,
        "frontendFields": frontend,
        "sections": SECTIONS,
        "initial": dict(INITIAL_OVERRIDES),
        "randomRegions": list(D.RANDOM_REGIONS),
        "motifs": list(D.MOTIF_NAMES),
        "presets": {k: dict(v) for k, v in D.PRESETS.items()},
    }