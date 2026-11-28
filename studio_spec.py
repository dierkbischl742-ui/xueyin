# -*- coding: utf-8 -*-
"""人体彩绘 Studio —— 数据表与控件 schema。

纯标准库，可脱离 ComfyUI 单独 import，方便离线测试。
本模块是「唯一数据源」：节点 INPUT_TYPES、提示词构建、前端面板（web/js/studio_spec.js）
都由这里生成，选项顺序永远一致。
"""

from collections import OrderedDict

try:  # ComfyUI 里以包方式加载
    from .paint_data import (
        STYLES,
        PALETTES,
        TECHNIQUES,
        LIGHTING,
        COVERAGE,
        QUALITY_POSITIVE,
        QUALITY_NEGATIVE,
        GUARD_NEGATIVE,
        detail_phrase,
    )
except ImportError:  # 独立测试
    from paint_data import (
        STYLES,
        PALETTES,
        TECHNIQUES,
        LIGHTING,
        COVERAGE,
        QUALITY_POSITIVE,
        QUALITY_NEGATIVE,
        GUARD_NEGATIVE,
        detail_phrase,
    )

STYLE_ORDER = list(STYLES.keys())          # 35 种风格，保持 paint_data 里的分组顺序
STYLE_LABELS = [STYLES[k]["zh"] for k in STYLE_ORDER]

# ---------------------------------------------------------------------------
# 彩绘部位：中文名 -> (英文位置短语, 附加标签)
# 左右以「人物自身」为准；没有来源标签的细分部位只用英文位置说明。
# ---------------------------------------------------------------------------
REGIONS = OrderedDict([
    ("面部", ("the face", "face paint")),
    ("颈部", ("the neck", "")),
    ("肩部", ("the shoulders", "")),
    ("左手臂", ("the left arm", "")),
    ("右手臂", ("the right arm", "")),
    ("左手部", ("the left hand", "")),
    ("右手部", ("the right hand", "")),
    ("胸部", ("the chest", "")),
    ("腹部", ("the abdomen", "")),
    ("腰侧", ("the sides of the waist", "")),
    ("背部", ("the back", "")),
    ("左大腿", ("the left thigh", "")),
    ("右大腿", ("the right thigh", "")),
    ("左小腿", ("the left calf", "")),
    ("右小腿", ("the right calf", "")),
    ("脚踝与脚背", ("the ankles and tops of the feet", "")),
])
REGION_NAMES = list(REGIONS.keys())

# 「自动随机部位」的候选池：面部不参与随机，只能靠「逐部位手选」指定
# （脸部彩绘会盖掉五官，通常是明确的意图，不该被随机抽到）
RANDOM_REGIONS = [r for r in REGION_NAMES if r != "面部"]

# ---------------------------------------------------------------------------
# 人物 / 视角
# ---------------------------------------------------------------------------
PEOPLE = OrderedDict([
    ("成年女性", "adult woman"),
    ("成年男性", "adult man"),
    ("不指定", ""),
])

BODY_TYPES = OrderedDict([
    ("不指定", ""),
    ("苗条修长", "a slender, tall figure"),
    ("S型火辣曲线", "a curvy S-shaped silhouette and a narrow waistline"),
    ("丰满坚挺纤细腰肢蜜桃臀", "a full-figured silhouette, a narrow waist and a rounded hip curve"),
    ("高挑匀称", "a tall, well-proportioned physique"),
    ("肉感丰腴", "a soft, full-fleshed figure"),
    ("骨感模特身材", "a lean, model-thin frame and visible bone structure"),
    ("舞蹈生紧致身材", "a toned dancer's physique and lean defined muscle"),
    ("健身型健康曲线", "an athletic fitness figure and healthy defined curves"),
])

SKIN_TONES = OrderedDict([
    ("不指定", ""),
    ("冷白肤色", "cool-toned porcelain-fair skin"),
    ("暖白肤色", "warm ivory skin"),
    ("自然光肤色", "naturally light, softly glowing skin"),
    ("自然米色肤色", "natural beige skin"),
    ("小麦肤色", "wheat-toned tan skin"),
    ("蜂蜜肤色", "honey-golden skin"),
    ("小麦棕肤色", "bronzed wheat-brown skin"),
    ("深棕肤色", "deep brown skin"),
])

ETHNICITY = OrderedDict([
    ("东亚人", "East Asian"),
    ("东南亚人", "Southeast Asian"),
    ("南亚人", "South Asian"),
    ("白人", "Caucasian"),
    ("黑人", "Black"),
    ("混血", "mixed-race"),
    ("不指定", ""),
])

VIEWS = OrderedDict([
    ("不指定", ""),
    ("正面", "front view"),
    ("背面", "back view"),
    ("左侧", "left side view"),
    ("右侧", "right side view"),
    ("四分之三侧面", "three-quarter view"),
    ("全身", "full body shot"),
    ("上半身", "upper body shot"),
    ("半身", "waist-up shot"),
    ("面部特写", "close-up of the face"),
    ("彩绘局部特写", "close-up of the painted skin"),
    ("低角度", "low angle shot"),
    ("高角度", "high angle shot"),
])

# ---------------------------------------------------------------------------
# 装扮（来自《女性造型及姿势参考》）
# ---------------------------------------------------------------------------
WARDROBE = OrderedDict([
    ("不指定", ""),
    ("日常·基础款", "casual everyday outfit with a loose shirt, knit sweater and jeans"),
    ("日常·通勤款", "smart commute look with a blazer, button-up shirt, straight trousers and low heels"),
    ("日常·轻熟款", "elegant slim knit top, long skirt and ankle boots"),
    ("日常·运动款", "sporty jacket, t-shirt, track trousers and running shoes"),
    ("日常·居家款", "loose knit sweater, cotton trousers and soft slippers"),
    ("风格·复古", "vintage high-waisted skirt, blouse, beret and retro leather shoes"),
    ("风格·甜美", "light pastel dress with a knit cardigan and hair accessories"),
    ("风格·极简", "minimal plain top with tailored trousers and simple accessories"),
    ("风格·街头", "streetwear cropped jacket, baggy trousers, sneakers and a crossbody bag"),
    ("风格·职业制服", "well-fitted professional uniform"),
    ("风格·礼服", "long evening gown with understated jewellery"),
    ("古风·古典日常", "classic cross-collar hanfu-style top with a long skirt and cloth shoes"),
    ("古风·侠客装束", "wuxia swordsman outfit with a short jacket, waist sash and tall boots"),
    ("古风·宫廷礼服", "layered palace gown with an ornate hairstyle and small ornaments"),
    ("古风·奇幻旅装", "fantasy traveller outfit with a cloak, leather belt, boots and a satchel"),
    ("古风·仙气风格", "flowing pale layered gown with gauzy sleeves and long ribbons"),
    ("泳装·经典三角比基尼", "classic triangle bikini"),
    ("泳装·挂脖比基尼", "halter-neck bikini"),
    ("泳装·抹胸比基尼", "bandeau bikini"),
    ("泳装·高腰比基尼", "high-waisted bikini"),
    ("泳装·运动型比基尼", "sporty bikini with wide straps"),
    ("泳装·长袖防晒泳衣", "long-sleeve rash guard swimsuit"),
    ("泳装·连体泳衣", "one-piece swimsuit"),
    ("内衣·无钢圈文胸", "wireless soft-cup bra"),
    ("内衣·运动内衣", "sports bra"),
    ("内衣·背心式内衣", "simple vest-style bra"),
    ("内衣·蕾丝内衣", "lace-trimmed underwear set"),
])

SHOES = OrderedDict([
    ("不指定", ""),
    ("尖头高跟鞋", "pointed-toe high heels"),
    ("细跟鞋", "stiletto heels"),
    ("粗跟鞋", "block-heel shoes"),
    ("圆头高跟鞋", "round-toe heels"),
    ("玛丽珍高跟鞋", "mary-jane heels"),
    ("高跟凉鞋", "strappy high-heeled sandals"),
    ("厚底高跟鞋", "platform heels"),
    ("踝靴", "ankle boots"),
    ("长靴", "tall boots"),
    ("帆布鞋", "canvas sneakers"),
    ("运动鞋", "running shoes"),
    ("布鞋", "cloth shoes"),
    ("光脚", "barefoot"),
])

# ---------------------------------------------------------------------------
# 姿势（站姿 / 坐姿 / 手部动作，来自《女性造型及姿势参考》）
# ---------------------------------------------------------------------------
POSES = OrderedDict([
    ("不指定", ""),
    ("自然站立", "standing naturally with feet slightly apart and shoulders relaxed"),
    ("单腿承重", "standing with the weight on one leg, the other leg relaxed"),
    ("侧身回望", "turned to the side with the head looking back over the shoulder"),
    ("双手交握", "hands loosely clasped in front of the body"),
    ("手插口袋", "one hand tucked into a pocket, no hunched shoulders"),
    ("扶墙或栏杆", "resting one hand on a wall or railing"),
    ("迈步前行", "walking forward mid-stride with natural arm swing"),
    ("背对镜头", "seen from behind, head slightly turned to one side"),
    ("正坐", "sitting upright with hands resting on the knees"),
    ("侧坐", "seated sideways with legs together or slightly offset"),
    ("靠椅背", "leaning back in a chair with relaxed shoulders"),
    ("桌边阅读", "reading at a table, one hand holding the page"),
    ("托腮沉思", "chin resting lightly on the fingers, gaze off to the side"),
    ("俯身交谈", "leaning slightly forward as if in conversation"),
    ("坐在台阶", "sitting on steps with palms resting beside the body"),
    ("轻握杯子", "holding a cup with both hands"),
    ("翻书", "turning a page, eyes on the book"),
    ("整理袖口", "adjusting a sleeve cuff"),
    ("整理头发", "tucking a strand of hair behind the ear"),
    ("轻扶包带", "fingers resting on a bag strap"),
    ("回头看向声音来源", "head turning toward a sound, the turn led by the head"),
    ("握住手机", "holding a phone with a relaxed wrist"),
])

# ---------------------------------------------------------------------------
# 场景（来自《室内与室外场景》）
# ---------------------------------------------------------------------------
INDOOR = OrderedDict([
    ("不指定", ""),
    ("书店", "inside a bookstore"),
    ("咖啡厅", "inside a café"),
    ("图书馆", "inside a library"),
    ("餐厅", "inside a restaurant"),
    ("酒吧", "inside a bar"),
    ("便利店", "inside a convenience store"),
    ("花店", "inside a flower shop"),
    ("服装店", "inside a clothing boutique"),
    ("商场", "inside a shopping mall"),
    ("美术馆", "inside an art gallery"),
    ("博物馆", "inside a museum"),
    ("电影院", "inside a cinema"),
    ("诊所 / 医院", "inside a clinic"),
    ("学校教室", "inside a school classroom"),
    ("办公室", "inside an office"),
    ("会议室", "inside a meeting room"),
    ("酒店大堂", "in a hotel lobby"),
    ("民宿房间", "inside a guesthouse room"),
    ("公寓客厅", "in a living room"),
    ("厨房", "in a kitchen"),
    ("地铁站厅", "inside a subway station hall"),
    ("火车站候车室", "in a railway station waiting room"),
    ("机场候机厅", "in an airport departure hall"),
    ("健身房", "inside a gym"),
    ("台球厅", "inside a pool hall"),
    ("洗衣店", "inside a laundrette"),
    ("理发店", "inside a barbershop"),
    ("KTV", "inside a karaoke lounge"),
    ("仓库", "inside a warehouse"),
    ("地下停车场", "in an underground car park"),
])

OUTDOOR = OrderedDict([
    ("不指定", ""),
    ("街道 / 巷子", "on a city street or alley"),
    ("公园", "in a public park"),
    ("广场", "in an open square"),
    ("河边 / 湖边", "beside a river or lake"),
    ("海边 / 沙滩", "on a beach"),
    ("山路 / 山顶", "on a mountain path or summit"),
    ("森林 / 林间空地", "in a forest clearing"),
    ("菜市场", "in a street market"),
    ("夜市", "in a night market"),
    ("校园操场", "on a school sports field"),
    ("篮球场", "on an outdoor basketball court"),
    ("足球场", "on a football pitch"),
    ("天台", "on a rooftop"),
    ("阳台", "on a balcony"),
    ("公交站", "at a bus stop"),
    ("地铁出入口", "at a subway entrance"),
    ("火车站广场", "on the square in front of a railway station"),
    ("停车场", "in a car park"),
    ("加油站", "at a petrol station"),
    ("建筑工地", "on a construction site"),
    ("乡村小路", "on a country lane"),
    ("稻田 / 田野", "in rice paddies or open fields"),
    ("桥上 / 桥下", "on or beneath a bridge"),
    ("游乐园", "in an amusement park"),
    ("动物园", "at a zoo"),
    ("露营地", "at a campsite"),
    ("码头", "on a pier"),
    ("古镇街巷", "in an old-town alleyway"),
    ("废弃工厂外", "outside an abandoned factory"),
])

PROPS = OrderedDict([
    ("无", ""),
    ("剑", "holding a sword"),
    ("油纸伞", "holding an oiled-paper umbrella"),
    ("花束", "holding a bouquet of flowers"),
    ("折扇", "holding a folding fan"),
    ("酒杯", "holding a wine glass"),
    ("杯子", "holding a cup"),
    ("书", "holding a book"),
    ("手机", "holding a phone"),
    ("相机", "holding a camera"),
    ("斗笠", "wearing a bamboo hat"),
    ("长鞭", "holding a long whip"),
])

# ---------------------------------------------------------------------------
# 彩绘强度类修饰
# ---------------------------------------------------------------------------
SIZES = OrderedDict([
    ("小面积点缀", "a small painted accent"),
    ("中面积", "a medium painted area"),
    ("大面积覆盖", "a large painted area covering most of the selected region"),
])

LAYOUTS = OrderedDict([
    ("顺身体曲线", "following the natural contours of the body"),
    ("环绕", "wrapping around the limb"),
    ("纵向", "arranged vertically"),
    ("横向", "arranged horizontally"),
    ("居中对称", "a centred symmetric arrangement"),
])

GLOW = OrderedDict([
    ("关闭", ""),
    ("开启", "fluorescent pigment that glows under UV light"),
])

COVERAGE_LABELS = OrderedDict([
    ("分部位", None),
    ("面部重点", "face"),
    ("上半身", "upper_body"),
    ("全身", "full_body"),
])

MODES = ["自动随机部位", "逐部位手选"]


def _palette_by_zh():
    return OrderedDict((v[0], (k, v[1])) for k, v in PALETTES.items())


def _technique_by_zh():
    return OrderedDict((v[0], (k, v[1])) for k, v in TECHNIQUES.items())


def _lighting_by_zh():
    return OrderedDict((v[0], (k, v[1])) for k, v in LIGHTING.items())


PALETTE_BY_ZH = _palette_by_zh()
TECHNIQUE_BY_ZH = _technique_by_zh()
LIGHTING_BY_ZH = _lighting_by_zh()

# ---------------------------------------------------------------------------
# 控件 schema（顺序 = 节点 ID 顺序 = 面板显示顺序）
# ---------------------------------------------------------------------------
FIELDS = OrderedDict()


def _add(name, spec):
    FIELDS[name] = spec


_add("生成模式", {"type": "combo", "label": "生成模式", "options": list(MODES)})
_add("随机部位数", {"type": "int", "label": "随机部位数", "default": 4,
                    "min": 1, "max": len(RANDOM_REGIONS)})
_add("配色", {"type": "combo", "label": "配色", "options": ["随机"] + list(PALETTE_BY_ZH.keys())})
_add("技法", {"type": "combo", "label": "技法", "options": ["随机"] + list(TECHNIQUE_BY_ZH.keys())})
_add("面积", {"type": "combo", "label": "面积", "options": ["随机"] + list(SIZES.keys())})
_add("排布", {"type": "combo", "label": "排布", "options": ["随机"] + list(LAYOUTS.keys())})
_add("发光效果", {"type": "combo", "label": "发光效果", "options": ["关闭", "开启", "随机"]})
_add("覆盖形式", {"type": "combo", "label": "覆盖形式", "options": list(COVERAGE_LABELS.keys())})

_add("人物", {"type": "combo", "label": "人物", "options": list(PEOPLE.keys())})
_add("人种", {"type": "combo", "label": "人种", "options": ["随机"] + list(ETHNICITY.keys())})
_add("身材", {"type": "combo", "label": "身材",
              "options": ["不指定", "随机"] + [k for k in BODY_TYPES if k != "不指定"]})
_add("肤色", {"type": "combo", "label": "肤色",
              "options": ["不指定", "随机"] + [k for k in SKIN_TONES if k != "不指定"]})
_add("视角", {"type": "combo", "label": "视角", "options": ["随机"] + list(VIEWS.keys())})

_add("服饰", {"type": "combo", "label": "服饰", "options": ["随机"] + list(WARDROBE.keys())})
_add("鞋类", {"type": "combo", "label": "鞋类", "options": ["随机"] + list(SHOES.keys())})

_add("姿势", {"type": "combo", "label": "姿势", "options": ["随机"] + list(POSES.keys())})
_add("场景类型", {"type": "combo", "label": "场景类型", "options": ["室内", "室外", "都适用"]})
_add("室内场景", {"type": "combo", "label": "室内场景", "options": ["随机"] + list(INDOOR.keys())})
_add("室外场景", {"type": "combo", "label": "室外场景", "options": ["随机"] + list(OUTDOOR.keys())})
_add("道具", {"type": "combo", "label": "道具", "options": ["随机"] + list(PROPS.keys())})

for _r in REGION_NAMES:
    _add("彩绘种类-%s" % _r, {
        "type": "combo",
        "label": "彩绘种类-%s" % _r,
        "options": ["关闭", "随机图案"] + STYLE_LABELS,
        "region": _r,
    })

_add("打光", {"type": "combo", "label": "打光", "options": ["随机"] + list(LIGHTING_BY_ZH.keys())})
_add("细节密度", {"type": "int", "label": "细节密度", "default": 6, "min": 1, "max": 10})
_add("艺术向保护", {"type": "combo", "label": "艺术向保护", "options": ["开启", "关闭"]})
_add("画质词", {"type": "combo", "label": "画质词", "options": ["开启", "关闭"]})
_add("seed", {"type": "seed", "label": "采样种子", "default": 0})
_add("额外描述", {"type": "text", "label": "额外描述", "default": ""})


# ---------------------------------------------------------------------------
# 面板分组布局：rows 里每格是 (字段名, 占几列)，整体 2 列网格
# 只有「其他参数」带 collapsed 键 —— 可折叠分组。
# ---------------------------------------------------------------------------
SECTIONS = [
    {"id": "style", "title": "主题 · 风格", "rows": [
        [("生成模式", 1), ("随机部位数", 1)],
        [("配色", 1), ("技法", 1)],
        [("面积", 1), ("排布", 1)],
        [("发光效果", 1), ("覆盖形式", 1)],
    ]},
    {"id": "model", "title": "人物 · MODEL", "rows": [
        [("人物", 1), ("人种", 1)],
        [("身材", 1), ("肤色", 1)],
        [("视角", 1)],
    ]},
    {"id": "wardrobe", "title": "装扮 · WARDROBE", "rows": [
        [("服饰", 1), ("鞋类", 1)],
    ]},
    {"id": "action", "title": "动作 · 场景", "rows": [
        [("姿势", 1), ("场景类型", 1)],
        [("室内场景", 1), ("室外场景", 1)],
        [("道具", 1)],
    ]},
    {"id": "paint", "title": "彩绘种类 · BODY / PAINT", "rows":
        [[("彩绘种类-%s" % r, 2)] for r in REGION_NAMES]},
    {"id": "extra", "title": "其他参数", "collapsed": True, "rows": [
        [("打光", 1), ("细节密度", 1)],
        [("艺术向保护", 1), ("画质词", 1)],
        [("seed", 1)],
        [("额外描述", 2)],
    ]},
]


# 新节点落地时的初始值（前端 onNodeCreated 里套用；比下拉第一项更好用）
INITIAL_OVERRIDES = {
    "随机部位数": 4,
    "人物": "成年女性",
    "服饰": "日常·基础款",
    "鞋类": "尖头高跟鞋",
    "姿势": "自然站立",
    "细节密度": 6,
}


def widget_schema():
    """ComfyUI INPUT_TYPES()['required']。"""
    req = OrderedDict()
    for name, spec in FIELDS.items():
        t = spec["type"]
        if t == "combo":
            req[name] = (list(spec["options"]),)
        elif t == "int":
            req[name] = ("INT", {"default": spec["default"], "min": spec["min"],
                                 "max": spec["max"], "step": 1})
        elif t == "seed":
            req[name] = ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF,
                                 "control_after_generate": True})
        elif t == "text":
            req[name] = ("STRING", {"default": spec.get("default", ""), "multiline": True})
        else:  # pragma: no cover
            raise ValueError("未知控件类型: %r" % t)
    return req


def defaults():
    """字段默认值（与 ComfyUI 下拉/数值控件的默认一致，含新节点初始值）。"""
    out = OrderedDict()
    for name, spec in FIELDS.items():
        t = spec["type"]
        if t == "combo":
            out[name] = spec["options"][0]
        elif t in ("int", "seed"):
            out[name] = spec["default"]
        else:
            out[name] = spec.get("default", "")
    out.update(INITIAL_OVERRIDES)
    return out


def web_spec():
    """给前端面板用的结构（生成 web/js/studio_spec.js）。"""
    fields = OrderedDict()
    for name, spec in FIELDS.items():
        entry = {"type": spec["type"], "label": spec["label"]}
        if spec["type"] == "combo":
            entry["options"] = list(spec["options"])
        if spec["type"] in ("int", "seed"):
            if spec["type"] == "int":
                entry["min"] = spec["min"]
                entry["max"] = spec["max"]
            entry["default"] = spec["default"]
        if spec["type"] == "text":
            entry["default"] = spec.get("default", "")
        fields[name] = entry
    return {"fields": fields, "sections": SECTIONS, "initial": dict(INITIAL_OVERRIDES),
            "randomRegions": list(RANDOM_REGIONS)}