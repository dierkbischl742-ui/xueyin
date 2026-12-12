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
        MAKEUP_PRESETS,
        MAKEUP_BASE,
        EYESHADOWS,
        HAIR_MODES,
        HAIR_UNDERTONES,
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
        MAKEUP_PRESETS,
        MAKEUP_BASE,
        EYESHADOWS,
        HAIR_MODES,
        HAIR_UNDERTONES,
        detail_phrase,
    )

STYLE_ORDER = list(STYLES.keys())          # 55 种风格，保持 paint_data 里的分组顺序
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
    ("男人", "a man"),
    ("1个男人和1个女人", "a man and a woman"),
    ("1个男人", "one man"),
    ("1个女人", "one woman"),
    ("不指定", ""),
])

# 年龄段：只说年龄，不带「年轻/成熟」这类审美修饰，避免把风格往某个方向带
AGE_RANGES = OrderedDict([
    ("不指定", ""),
    ("18-20", "aged 18 to 20"),
    ("20-30", "aged 20 to 30"),
    ("30-40", "aged 30 to 40"),
    ("40-50", "aged 40 to 50"),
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
    ("中国人", "Chinese"),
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
# 角度（提取自《角度总表：低机位 vs 俯视》）
# 上仰窗口 5–15°（基准 8°，0° 废片，≥20° 脸被压成下巴）；
# 下俯窗口 30–55°（<20° 退化成平视，>70° 近乎平铺）。
# 两个方向互斥，所以做成同一个下拉，选了哪个就是哪个，不会混写。
# 「平视 0°」保留为可见的失败档，选了会给提示但照样出词。
# ---------------------------------------------------------------------------
ANGLES = OrderedDict([
    ("不指定", ""),
    ("随机", ""),
    ("上仰 5 度", "the camera tilted up about five degrees"),
    ("上仰 8 度", "the camera tilted up about eight degrees"),
    ("上仰 15 度", "the camera tilted up about fifteen degrees"),
    ("上仰 25 度", "the camera tilted up sharply about twenty-five degrees"),
    ("平视 0 度", "the camera held level, not tilted up or down"),
    ("下俯 30 度", "the camera tilted down about thirty degrees"),
    ("下俯 40 度", "the camera tilted down about forty degrees"),
    ("下俯 55 度", "the camera tilted down about fifty-five degrees"),
    ("下俯 70 度", "the camera tilted down about seventy degrees"),
])

ANGLE_UP = ("上仰 5 度", "上仰 8 度", "上仰 15 度", "上仰 25 度")
ANGLE_DOWN = ("下俯 30 度", "下俯 40 度", "下俯 55 度", "下俯 70 度")

# 「随机」池：只抽原文判定的可用窗口（上仰 5–15°、下俯 30–55°）。
# 平视 0°、上仰 25°、下俯 70° 是原文点名的失败/过度档，留作手选，不进随机。
ANGLE_SAFE = ("上仰 5 度", "上仰 8 度", "上仰 15 度", "下俯 30 度", "下俯 40 度", "下俯 55 度")

# ---------------------------------------------------------------------------
# 表情（17 档，来自用户清单）
# 全部写成「with + 名词短语」，直接接在人物主句末尾，不另起句；不含风格词。
# ---------------------------------------------------------------------------
EXPRESSIONS = OrderedDict([
    ("温柔浅笑", "a gentle faint smile"),
    ("清甜微笑", "a sweet light smile"),
    ("自然放松微笑", "a relaxed natural smile"),
    ("明朗笑容", "a bright cheerful smile"),
    ("平静自然", "a calm neutral expression"),
    ("冷静自信", "a cool confident expression"),
    ("克制沉静", "a restrained quiet expression"),
    ("专注", "a focused expression"),
    ("若有所思", "a thoughtful distant look"),
    ("清冷疏离", "a cool aloof expression"),
    ("明艳自信", "a vivid confident expression"),
    ("柔和严肃", "a soft serious expression"),
    ("微微惊讶", "a faintly surprised expression"),
    ("俏皮眨眼", "a playful wink"),
    ("慵懒放松", "a languid relaxed expression"),
    ("羞涩抿嘴", "a shy pressed-lips expression"),
    ("开怀大笑", "an open hearty laugh"),
])

EXPRESSION_POOL = list(EXPRESSIONS.keys())

# ---------------------------------------------------------------------------
# 构图尺寸（画幅比例）
# 抽屉里的可选项分成两类：不写尺寸词的控制项（跟随预设 / 不使用），
# 以及 11 个具体比例——选中后只在提示词里补一句画幅描述，
# 具体像素尺寸由外部的 EmptyLatent / 尺寸节点决定（建议值写进「参数说明」）。
# 用户清单里的笔误按标准比例归位：4.5→4:5、3:.2→3:2、43→4:3。
# ---------------------------------------------------------------------------
FRAMES = OrderedDict([
    ("跟随预设", ("", None)),
    ("随机抽取", ("", None)),
    ("不使用", ("", None)),
    ("2:3竖构图", ("a vertical 2:3 frame", "1024x1536")),
    ("3:4竖构图", ("a vertical 3:4 frame", "1152x1536")),
    ("4:5竖构图", ("a vertical 4:5 frame", "1224x1536")),
    ("9:16竖构图", ("a tall vertical 9:16 frame", "864x1536")),
    ("9:21竖构图", ("an extra-tall vertical 9:21 frame", "656x1536")),
    ("1:1方形构图", ("a square 1:1 frame", "1024x1024")),
    ("3:2横构图", ("a horizontal 3:2 frame", "1536x1024")),
    ("4:3横构图", ("a horizontal 4:3 frame", "1536x1152")),
    ("5:4横构图", ("a horizontal 5:4 frame", "1536x1224")),
    ("16:9横构图", ("a wide 16:9 frame", "1536x864")),
    ("21:9横构图", ("a wide 21:9 frame", "1536x656")),
])

# 「随机抽取」的池：11 个具体比例
FRAME_POOL = [k for k, (txt, _) in FRAMES.items() if txt]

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

# 内裤：单独一个下拉，所以「无」要单列（服饰里的「不指定」管不到它）
PANTS = OrderedDict([
    ("蕾丝内裤", "lace-trimmed panties"),
    ("真丝内裤", "silk panties"),
    ("蕾丝丁字内裤", "lace thong panties"),
])

# 胸罩：按《胸罩款式分类》整理（同样单列一个下拉）
# 原文第 21 项「上空文胸」= 实际裸露，未收录：# 它与节点的「艺术向保护」直接冲突
BRAS = OrderedDict([
    # 一、罩杯形态与塑形
    ("塑形·低胸罩杯", "a deep plunge bra"),
    ("塑形·集中上托", "a push-up bra"),
    ("塑形·水罩杯凝胶罩杯", "a gel-cup bra"),
    ("塑形·无痕", "a seamless contoured T-shirt bra"),
    ("塑形·压缩尺寸", "a minimizer bra"),
    ("塑形·全罩杯", "a full-cup bra"),
    ("塑形·平台式", "a balconette bra"),
    ("塑形·半罩杯", "a demi-cup bra"),
    ("塑形·开架式", "an open-cup shelf bra"),
    # 二、结构支撑
    ("支撑·有钢圈", "an underwire bra"),
    ("支撑·无钢圈软罩杯", "a soft-cup wireless bra"),
    ("支撑·前扣式", "a front-closure bra"),
    # 三、肩带与背带
    ("肩带·狭带", "a bandeau bra"),
    ("肩带·透明肩带", "a clear-strap bra"),
    ("肩带·无肩带无背带", "a strapless backless bra"),
    ("肩带·贴附式", "an adhesive stick-on bra"),
    # 四、功能与人群
    ("功能·运动胸罩", "a sports bra"),
    ("功能·训练式", "a simple soft-cup training bra"),
    ("功能·哺乳用", "a nursing bra"),
    # 五、面料与透明感
    ("面料·网状薄织", "a sheer mesh bra"),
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
    ("铃铛", "holding a small bell"),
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

MODES = ["自动随机部位", "逐部位手选", "无", "不指定"]

# ---------------------------------------------------------------------------
# 人物姿势库：按四份清单分成四个独立分类，各自一个下拉。
# 来源：用户上传的姿势清单，只取「体式名 + 身体动作」，翻成纯动作描述；
# 原文里夹带的语域词（皮肤泛红 / 呻吟 / 眼神涣散 / 咬唇 等）一律不入词。
# 第五份《融合姿势》单独做成下面「融合姿势」下拉（体式 × 插入方式），不混进这四类。
# ---------------------------------------------------------------------------
YOGA_POSES = OrderedDict([
    # 瑜伽（40）
    ("坐立前屈", "seated forward bend, legs together and straight, torso folding over them toward the toes"),
    ("桥式", "bridge pose, lying on the back with feet planted and the hips lifted"),
    ("战士一式", "warrior I, front knee bent and back leg straight, both arms reaching overhead"),
    ("上犬式", "upward-facing dog, hands and feet planted with the chest lifted and the front of the body open"),
    ("鱼式", "fish pose, lying back with the chest arched high and the head dropped back"),
    ("头倒立", "headstand, crown of the head on the mat, hands clasped behind the head, both legs straight up"),
    ("半月式", "half moon, balancing on one leg with the other lifted back, one arm down and one arm up"),
    ("鹰式", "eagle pose, standing on one leg with the other wrapped around it and both arms interlocked in front"),
    ("哈奴曼式", "hanuman pose, front leg forward and back knee on the floor with the torso upright"),
    ("骆驼式", "camel pose, kneeling with both hands reaching back to the heels and the chest lifted"),
    ("半月扭转", "revolved half moon, balancing on one leg with the torso twisted and the top arm overhead"),
    ("龟式", "tortoise pose, seated with the legs folded in and the torso folded down over them"),
    ("火神式", "a deep low squat with one leg folded on the floor and the other hooked behind the upper arm"),
    ("双鸽式", "double pigeon, both lower legs stacked in front and the torso folded forward over them"),
    ("乌鸦式", "crow pose, both hands planted with the knees resting on the upper arms and the heels lifted"),
    ("三角式", "triangle pose, legs wide with one hand down at the ankle and the other arm pointing up"),
    ("兔式", "rabbit pose, kneeling with the forehead on the mat and the hips lifted high"),
    ("手抓脚背", "standing back-bend with the raised foot caught behind the back and the chest opening"),
    ("猛虎式", "tiger pose, on hands and knees with one leg lifted high toward the head"),
    ("牛面式", "cow face pose, seated with one leg folded up and the other folded under, hands clasped behind the back"),
    ("侧角式", "side angle pose, legs wide with the forearm on the knee and the torso leaning to one side"),
    ("舞王式", "dancer pose, standing on one leg with the other bent up behind and caught by the same-side hand"),
    ("犁式", "plow pose, lying on the back with both legs carried over the head to the floor behind"),
    ("鱼王扭转", "half lord of the fishes, seated with one leg crossed over the other and the torso twisted"),
    ("束角式", "bound angle pose, seated with the soles of the feet together and the knees falling open"),
    ("船式", "boat pose, seated with both legs lifted together and the arms reaching forward"),
    ("鸽王式", "pigeon pose, one leg folded in front, the other bent up behind and caught by the hand, chest lifted"),
    ("双角式", "wide-legged forward bend, standing with the feet wide and the crown of the head toward the floor"),
    ("孔雀式", "peacock pose, balancing on both hands with the body horizontal and the chest lifted"),
    ("蜥蜴式", "lizard pose, front leg in a deep lunge with the back knee down and both hands on the mat"),
    ("卧鸽式", "sleeping pigeon, one leg folded in front, the other stretched behind, torso folded down"),
    ("肩倒立", "shoulder stand, shoulders and head on the mat with both legs straight up"),
    ("三角侧伸展", "extended side angle, legs wide with the lower hand on the mat and the top arm stretched overhead"),
    ("下犬式", "downward-facing dog, hands and feet planted with the hips pushed to the highest point"),
    ("轮式", "wheel pose, lying back with hands and feet planted and the whole body arched"),
    ("战士三式", "warrior III, balancing on one leg with the other lifted level behind and the torso tipping forward"),
    ("站立抓趾", "standing hand-to-big-toe, balancing on one leg while the same-side hand holds the raised big toe"),
    ("树式", "tree pose, standing on one leg with the other foot against the inner thigh, palms together"),
    ("战士二式", "warrior II, legs wide with one arm out to the side and the torso turned toward the camera"),
    ("上犬B", "a deeper upward-facing dog with the chest fully open and the arms straight"),
])

FITNESS_POSES = OrderedDict([
    # 健身（35）
    ("卧推", "lying on a bench pressing a barbell up from the chest"),
    ("弓步转体", "a lunge with the torso twisting over the front leg"),
    ("蹲到底", "a full-depth squat taken all the way down"),
    ("钻石俯卧撑", "diamond push-ups with the hands close together under the chest"),
    ("平板支撑", "a forearm plank held with the body in one straight line"),
    ("罗马硬拉", "a romanian deadlift, hinging at the hips with the bar close to the legs"),
    ("双杠臂屈伸", "dips on parallel bars with the elbows bending behind the body"),
    ("俯卧撑", "push-ups in a straight plank with the elbows tracking back"),
    ("壶铃深蹲", "a squat holding a kettlebell at the chest"),
    ("悬垂举腿", "hanging from a bar with both legs raised in front"),
    ("硬拉", "a conventional deadlift lifting the bar from the floor"),
    ("壶铃摆荡", "a kettlebell swing hiking the bell back then driving the hips forward"),
    ("卷腹", "crunches with the shoulder blades lifting off the floor"),
    ("杯式深蹲", "a goblet squat holding a weight at the chest"),
    ("硬拉锁定", "a deadlift at lockout, standing tall with the bar at the hips"),
    ("侧平板", "a side plank propped on one forearm with the body in one line"),
    ("臀推", "a hip thrust with the upper back on a bench and the hips driven up"),
    ("相扑深蹲", "a sumo squat with the feet wide and the toes turned out"),
    ("臀桥", "a glute bridge lying on the floor with the hips lifted"),
    ("杠铃臀桥", "a barbell glute bridge with the bar across the hips"),
    ("单臂划船", "a one-arm row with the torso hinged over and the elbow driving back"),
    ("顶峰臀桥", "a glute bridge held at the very top with the hips fully extended"),
    ("站姿推举", "a standing overhead press driving the bar straight up"),
    ("深蹲", "a barbell back squat with the hips sitting down between the heels"),
    ("箭步蹲", "a forward lunge with both knees bent to ninety degrees"),
    ("保加利亚提膝", "a bulgarian split squat with the back foot elevated, finishing in a knee raise"),
    ("站姿硬拉", "a standing deadlift with the bar hanging at arm's length"),
    ("引体向上", "pull-ups hanging from a bar with the chin rising to it"),
    ("两头起", "a v-up crunch bringing the hands and feet together above the hips"),
    ("单腿硬拉", "a single-leg deadlift hinging forward with one leg lifted behind"),
    ("俄罗斯转体", "russian twists seated with the torso rotating side to side"),
    ("保加利亚蹲", "a bulgarian split squat with the back foot on a bench"),
    ("俯身划船", "a bent-over barbell row with the torso hinged forward"),
    ("山羊挺身", "a back extension arched over a bench"),
    ("单腿蹲", "a pistol squat down on one leg with the other held out in front"),
])

GYMNASTICS_POSES = OrderedDict([
    # 体操（30）
    ("团后两周", "a double back tuck, both knees tucked to the chest through two rotations"),
    ("下桥", "a back bridge with hands and feet planted and the body arched over"),
    ("前团两周", "a double front tuck rotating forward with both knees tucked"),
    ("前手翻", "a front handspring over one hand into a landing"),
    ("倒立转体", "a pirouette in a handstand, turning while straight upside down"),
    ("倒立", "a straight handstand, body vertical over both hands"),
    ("劈叉跳", "a split jump with both legs opening wide in the air"),
    ("屈体前空翻", "a piked front flip with the body folded at the hips"),
    ("托马斯", "a thomas flair, legs circling around the body on the hands"),
    ("腹弹背撑", "a stomach bounce into a back support on the hands"),
    ("羊跳", "a sheep jump with the back arched and the heels drawn toward the head"),
    ("慢起手倒立", "a press to handstand, lifting the legs slowly to vertical"),
    ("挺身跳", "an arched jump with the chest opened and the legs trailing"),
    ("侧手翻", "a cartwheel over one hand to the side"),
    ("结环跳", "a ring jump with the back arched and the feet drawn toward the head"),
    ("头手翻", "a headspring rolling over the head onto the hands"),
    ("控桥", "a bridge held still with the body arched and the arms straight"),
    ("肩肘倒立", "a shoulder-elbow stand with the body vertical over the upper back"),
    ("踺子后翻", "a round-off into a back tuck"),
    ("屈前两周", "a double front pike rotating forward with the body folded"),
    ("后桥转体", "a back bridge twisting to one side"),
    ("单腿平衡", "a single-leg balance held still on one foot"),
    ("团身空翻", "a tucked flip with both knees drawn to the chest"),
    ("分腿前翻", "a straddle front rotation with the legs opened wide"),
    ("后手翻", "a back handspring onto the hands and over"),
    ("燕式平衡", "an arabesque, standing on one leg with the other lifted high behind and the torso level"),
    ("旋子转体", "a butterfly twist, spinning horizontally through the air"),
    ("侧空翻", "an aerial cartwheel, a no-hands side flip"),
    ("直体后空翻", "a layout back flip with the body kept straight"),
    ("直体侧空", "a layout side flip with the body kept straight"),
])

SPLIT_POSES = OrderedDict([
    # 一字马（16）
    ("空中一字马", "an aerial split with both legs opened wide in the air"),
    ("对墙竖叉左", "a front split with the left leg forward, using the wall for support"),
    ("竖叉左前", "a full front split with the left leg forward and the right leg straight back"),
    ("俯卧横叉", "a middle split lying face down with both legs opened to the sides"),
    ("蹬墙一字马", "a split driven up against the wall"),
    ("仰卧竖叉左", "a supine front split with the left leg lifted straight overhead"),
    ("蹬墙一字马左", "a split pressed against the wall with the left leg leading"),
    ("坐地横叉", "a seated middle split with both legs opened wide on the floor"),
    ("对墙横叉", "a middle split taken against the wall"),
    ("对墙竖叉右", "a front split with the right leg forward, using the wall for support"),
    ("竖叉右前", "a full front split with the right leg forward and the left leg straight back"),
    ("站立一字马", "a standing split with one leg lifted high and the torso folding toward it"),
    ("单腿站立劈叉", "a one-leg standing split, supporting on one foot with the other raised straight up"),
    ("倒立一字马", "a split held upside down in a handstand"),
    ("站立一字马右", "a standing split with the right leg lifted high"),
    ("仰卧竖叉右", "a supine front split with the right leg lifted straight overhead"),
])

# 分类名 -> (表, 控件名)，供控件生成与提示词拼接共用
LIB_GROUPS = OrderedDict([
    ("瑜伽", (YOGA_POSES, "瑜伽姿势")),
    ("健身", (FITNESS_POSES, "健身姿势")),
    ("体操", (GYMNASTICS_POSES, "体操姿势")),
    ("一字马", (SPLIT_POSES, "一字马姿势")),
])

# ---------------------------------------------------------------------------
# 融合姿势（第五份《融合姿势》500 行）
# 原文每行 = 体式名 + 性行为插入 + 手部/躯干/表情/体表四类碎片，且碎片自相矛盾
# （腾空劈叉跳配「后背贴地」这类），整段照抄会把画面写崩。所以只取两件事：
#   1) 体式名（33 种，全部来自上面四张表，英文直接复用，不另译）；
#   2) 插入方式（原文出现三种：阴道 / 阴道深处顶到花心 / 肛门）。
# 手部、躯干、表情、体表那几类碎片按四张表的同一规矩不收（互相冲突且语域词多）。
# 500 行里实际覆盖了 33×3 中的 94 种组合；余下 5 种（鱼式·肛门、蜥蜴式·肛门、
# 平板支撑·肛门、相扑深蹲·肛门、束角式·肛门）按同一规则补齐，供下拉整齐浏览。
# ---------------------------------------------------------------------------
FUSION_ACTS = OrderedDict([
    ("阴道", "with a man's erect penis fully inserted into her vagina"),
    ("阴道深处", "with a man's erect penis driven deep into her vagina, its tip pressed against her cervix"),
    ("肛门", "with a man's erect penis fully inserted into her anus"),
])

# 原文出现过的 33 种体式（顺序即下拉里的分组顺序）
FUSION_POSE_NAMES = [
    "仰卧竖叉右", "仰卧竖叉左", "竖叉右前", "竖叉左前", "空中一字马", "坐地横叉", "对墙横叉",
    "倒立一字马", "蹬墙一字马", "蹬墙一字马左", "单腿站立劈叉", "劈叉跳",
    "深蹲", "相扑深蹲", "保加利亚蹲", "保加利亚提膝", "站姿硬拉", "俯身划船", "平板支撑", "顶峰臀桥",
    "控桥", "轮式", "桥式", "燕式平衡",
    "乌鸦式", "鱼式", "鹰式", "鸽王式", "犁式", "束角式", "蜥蜴式", "舞王式", "托马斯",
]

_FUSION_POSE_EN = {}
for _table in (SPLIT_POSES, YOGA_POSES, GYMNASTICS_POSES, FITNESS_POSES):
    for _name, _en in _table.items():
        _FUSION_POSE_EN.setdefault(_name, _en)

FUSION_POSES = OrderedDict([
    ("%s·%s" % (_name, _act), "%s, %s" % (_FUSION_POSE_EN[_name], _act_en))
    for _name in FUSION_POSE_NAMES
    for _act, _act_en in FUSION_ACTS.items()
])

FUSION_POSE_POOL = list(FUSION_POSES.keys())

# ---------------------------------------------------------------------------
# 自慰姿势（《自慰姿势.txt》300 行）
# 原文每行 = 工具名 + 「她独自用 X 研磨/顶入/塞入/活塞…」+ 一句附加结果 + 四类身体碎片。
# 与《融合姿势》同构，处理方式也一致：只取「工具 + 附加结果」两件事。
#   工具 12 种（震动玩具 / 震动棒 / 手指 / 按摩棒 / 假阴茎 / 跳蛋 / 床沿 / 吸吮器 /
#              拉珠 / 枕头 / 仿真阳具 / 玩具深插），各自的动词固定，按工具定；
#   附加结果 5 种（整根没入 / 顶到深处 / 肛门 / 阴蒂 / 阴唇），原文写成 8 种说法，
#              归并成这 5 类。
# 12×5=60 格，原文实际覆盖 58 格（缺 手指·肛门、假阴茎·肛门），按同一规则补齐。
# 手部 / 躯干 / 表情 / 体表那四类碎片照旧不收（互相冲突、语域词多）。
# 「手指」的附加句另写一套（用 her fingers / 指节），避免和玩具句的人称撞车。
# ---------------------------------------------------------------------------
MASTURBATION_TOOLS = OrderedDict([
    ("震动玩具", "rubbing a vibrating toy over herself"),
    ("震动棒", "holding a vibrator against herself and grinding it in place"),
    ("手指", "fingering herself"),
    ("按摩棒", "grinding a massager wand against herself"),
    ("假阴茎", "working a dildo into herself"),
    ("跳蛋", "grinding a bullet vibrator against herself"),
    ("床沿", "rubbing herself against the edge of the bed"),
    ("吸吮器", "holding a suction toy pressed tight against herself"),
    ("拉珠", "sliding a string of anal beads into herself"),
    ("枕头", "riding a pillow and grinding down on it"),
    ("仿真阳具", "thrusting a realistic dildo in and out of herself"),
    ("玩具深插", "taking a toy all the way inside herself"),
])

MASTURBATION_EXTRAS = OrderedDict([
    ("整根没入", "with the shaft worked all the way in, buried to the hilt in her vagina"),
    ("顶到深处", "with the shaft worked to the deepest point, its tip pressed against her cervix"),
    ("肛门", "with a second toy seated fully in her anus at the same time"),
    ("阴蒂", "with the head pressed hard and rubbed over her clitoris"),
    ("阴唇", "with the surface pressed and dragged over her labia"),
])

# 手指专用的一套（原文「手指」那一批也是同样的五种附加结果）
MASTURBATION_HAND_EXTRAS = OrderedDict([
    ("整根没入", "with two fingers worked all the way in, buried to the knuckles in her vagina"),
    ("顶到深处", "with her fingers worked to the deepest point, their tips pressed against her cervix"),
    ("肛门", "with one finger worked fully into her anus at the same time"),
    ("阴蒂", "with her fingertips pressed hard and rubbed over her clitoris"),
    ("阴唇", "with her fingertips pressed and dragged over her labia"),
])

MASTURBATION_POSES = OrderedDict([
    ("%s·%s" % (_tool, _way),
     "%s, %s" % (_en, (MASTURBATION_HAND_EXTRAS if _tool == "手指" else MASTURBATION_EXTRAS)[_way]))
    for _tool, _en in MASTURBATION_TOOLS.items()
    for _way in MASTURBATION_EXTRAS
])

MASTURBATION_POOL = list(MASTURBATION_POSES.keys())

# ---------------------------------------------------------------------------
# 男女性爱姿势（《男女性爱姿势.txt》300 行）
# 原文每行 = 姿势描述 + 插入句 + 四类身体碎片；姿势只有 15 种，插入句 8 种说法。
# 同样只取「姿势 + 插入方式」，身体碎片（手部 / 躯干 / 表情 / 体表）不收。
#   15 种姿势 × 4 种插入方式 = 60 档；
#   插入方式由原文 8 种说法归并：整根插入 / 顶到花心 / 深埋嵌紧 / 抽插。
# 300 行覆盖 58 格（缺 抬腿压胸·整根插入、压腿正入·抽插），按同一规则补齐。
# 这 15 个姿势名不在四张体式表里，英文单独写（都按「她 + 男方在哪」两句式）。
# ---------------------------------------------------------------------------
SEX_POSITIONS = OrderedDict([
    ("站姿盘腰", "standing and lifted with her legs wrapped around his waist"),
    ("跪坐后仰", "kneeling and leaning back with her chest lifted"),
    ("抬腿压胸", "lying on her back with both legs pressed toward her shoulders"),
    ("盘坐贴腰", "sitting cross-legged with her hips pushed forward against him"),
    ("仰面大张", "lying on her back with both legs spread wide open"),
    ("女上位", "on top and straddling him"),
    ("单腿跪地", "kneeling on one knee with the other leg stretched out to the side"),
    ("压腿正入", "lying face to face with her legs pressed back, taken from the front"),
    ("坐姿缠腰", "seated with her legs wrapped around his hips"),
    ("侧卧抬腿", "lying on her side with the top leg raised onto his shoulder"),
    ("传教士", "missionary position, him above her between her legs"),
    ("后入", "taken from behind on all fours with her hips raised"),
    ("坐凳后入", "sitting on a bench with her hips pushed back onto him from behind"),
    ("汤勺式", "spooning, both on their sides with him pressed up behind her"),
    ("俯卧压背", "lying face down with him pressing down over her back"),
])

SEX_ACTS = OrderedDict([
    ("整根插入", "with his erect penis fully inserted into her vagina"),
    ("顶到花心", "with his penis driven in to the deepest point, its tip pressed against her cervix"),
    ("深埋嵌紧", "with his penis buried to the hilt and held tight inside her"),
    ("抽插", "thrusting in and out of her with a wet sound"),
])

SEX_POSES = OrderedDict([
    ("%s·%s" % (_pos, _act), "%s, %s" % (_pos_en, _act_en))
    for _pos, _pos_en in SEX_POSITIONS.items()
    for _act, _act_en in SEX_ACTS.items()
])

SEX_POOL = list(SEX_POSES.keys())

# ---------------------------------------------------------------------------
# 摄影风格（25 种，来自《AI 摄影风格详解》）
# 只留「怎么拍」的那半句：布光 / 机位 / 色彩 / 景深 / 质感。
# 原文里的主题词（香水瓶、汉堡、戒指、旅行者…）全部剔除——本节点画的是人。
# 「高调」与「低调」是同一个词的两向，故合为一项。
# ---------------------------------------------------------------------------
PHOTO_STYLES = OrderedDict([
    ("编辑摄影", "editorial photography, art-directed composition, controlled lighting, refined styling, restrained palette"),
    ("时尚摄影", "fashion photography, garment silhouettes kept sharp, soft side light, natural fabric folds, precise tailoring"),
    ("生活方式摄影", "lifestyle photography, soft daylight, relaxed natural pose, real domestic setting, gently blurred background"),
    ("纪实摄影", "documentary photography, natural available light, slightly imperfect framing, ordinary environment, observational"),
    ("街头摄影", "street photography, overcast daylight, storefront reflections, soft background passers-by, slightly imperfect framing"),
    ("电影感摄影", "cinematic photography, layered depth of field, motivated practical light, wide framing, restrained filmic grade"),
    ("高调 / 低调", "high-key and low-key lighting control, either a bright seamless white set with a large soft frontal source, or a near-black studio with a narrow soft key and deep shadows, real skin texture either way"),
    ("黄金时段摄影", "golden-hour photography, low warm backlight, soft rim light on the hair, long natural shadows, warm true skin tones"),
    ("直接闪光摄影", "direct flash photography, hard on-axis front light, crisp wall shadow, dim ambient room, candid pose"),
    ("黑白摄影", "black and white photography, rich tonal grayscale, deep controlled shadows, fine skin and fabric texture, subtle grain"),
    ("模拟胶片摄影", "35mm analog film look, fine organic grain, soft edge sharpness, gentle highlight roll-off, moderate saturation"),
    ("复古快照摄影", "vintage snapshot look, point-and-shoot framing, slightly missed focus, direct flash falloff, fine grain, mild colour shift"),
    ("极简摄影", "minimalist photography, generous negative space, simple geometry, one visual centre, soft studio light, subtle contact shadow"),
    ("艺术摄影", "fine-art photography, concept first, muted restrained palette, soft window light, elongated quiet shadow"),
    ("超现实主义摄影", "surreal photography, photographic realism with impossible proportions, dreamlike scale, high-fashion finish"),
    ("电商产品摄影", "e-commerce photography, colour and proportion accurate, soft even studio light, natural contact shadow, clear three-quarter view"),
    ("奢华产品摄影", "luxury product photography, controlled soft side light, precise specular edges, deep neutral background, generous negative space"),
    ("美食摄影", "food photography, soft side window light, believable shallow depth of field, honest texture, no plastic sheen"),
    ("美妆摄影", "beauty photography, large soft light from camera left, sharp catchlights, refined makeup, visible pores and fine skin texture"),
    ("企业形象照摄影", "corporate headshot, eye-level, soft grey studio background, softbox fill, real skin texture, restrained retouch"),
    ("建筑与室内摄影", "architectural interior photography, eye-level wide framing, straight verticals, balanced window light, true material texture"),
    ("微距摄影", "macro photography, very close focus, narrow realistic depth of field, soft directional specular highlights, background falling away"),
    ("运动与动作摄影", "sports action photography, low angle, sharp subject with slight motion blur behind, directional late-day light"),
    ("旅行摄影", "travel photography, authentic location detail over generic scenery, soft directional sun, candid destination feel"),
])

PHOTO_STYLE_POOL = list(PHOTO_STYLES.keys())

# ---------------------------------------------------------------------------
# 场景库（第一批，来自《Luori-Sunset 场景分类大全》）
# 只做「核心场景地点 35」+「具体室内地点 66」两类，其余分类下一轮再补。
# 键名里的「居住·」等前缀只是分类标记，提示词里不出现。
# 原文的「情趣场景」拆成独立下拉「情趣场景」（40 档），与本库并列、互斥。
# ---------------------------------------------------------------------------
SCENE_CORE = OrderedDict([
    ("夏日庭院", "in a dense summer garden with leafy branches"),
    ("林间小径", "on a narrow forest path surrounded by tall trees"),
    ("咖啡馆卡座", "in a warm wood cafe with deep-toned leather booths"),
    ("咖啡馆窗边", "at a window seat of a street-side cafe"),
    ("奶油色公寓", "in a bright cream-toned apartment living room"),
    ("办公休息区", "in a clean lounge corner inside a modern office building"),
    ("酒店走廊", "in a modern hotel corridor with carpeted floor"),
    ("室内门廊", "in an interior doorway linking rooms to a corridor"),
    ("高级灰影棚", "in a high-end grey photography studio with a clean backdrop"),
    ("新中式茶室", "in a new-Chinese tearoom with clear wooden structure"),
    ("复古茶餐厅", "in a retro tea restaurant with booths and old-style decor"),
    ("都市街道", "on a sidewalk in a modern commercial district"),
    ("玻璃大堂", "in a building lobby with a large glass curtain wall"),
    ("酒店阳台", "on a hotel balcony facing an open view"),
    ("城市天台", "on a rooftop with a view of the city skyline"),
    ("海边", "on a flat wide-open seaside"),
    ("独立书店", "in an independent bookstore with neatly arranged shelves"),
    ("当代美术馆", "in a contemporary art gallery with white walls and a high ceiling"),
    ("花店", "in a street-side flower shop full of fresh flowers and plants"),
    ("室外网球场", "on an outdoor tennis court with clear court lines"),
    ("健身训练室", "in a bright fitness training room with neatly arranged equipment"),
    ("校园教室", "in a bright campus classroom with neat rows of desks"),
    ("校园操场", "on a campus playground with a red rubber running track"),
    ("室外篮球场", "on an outdoor basketball court with white boundary lines"),
    ("石拱桥", "on an old stone arch bridge spanning a river"),
    ("码头", "on a wooden pier with a few small boats moored"),
    ("海边灯塔", "at a white lighthouse standing on a headland"),
    ("温泉汤池", "in an open-air hot spring pool with rising steam"),
    ("沙滩", "on a beach of fine soft white sand"),
    ("竹林", "in a stand of tall green bamboo"),
    ("湖边", "on a lakeside with shimmering water"),
    # 古风建筑（新增）
    ("宫殿", "in a grand Chinese palace hall with vermilion columns and gilded beams"),
    ("道观", "in a mountain Taoist temple with dark timber halls and a stone courtyard"),
    ("寺庙", "in an old Buddhist temple courtyard with stone lanterns and weathered eaves"),
    ("亭子", "in a lakeside Chinese pavilion with upturned eaves and open railings"),
])

SCENE_INDOOR = OrderedDict([
    # 居住
    ("居住·采光客厅", "in a bright living room with wide windows and simple furnishings"),
    ("居住·奶油色卧室", "in a cream-toned bedroom with soft bedding"),
    ("居住·开放式厨房", "in an open kitchen with pale countertops and tidy cabinets"),
    ("居住·窗边书房", "in a home study with a desk near the window and neat bookshelves"),
    ("居住·石材浴室", "in a modern bathroom with pale stone walls and a large mirror"),
    ("居住·封闭阳台", "on an enclosed balcony with floor-to-ceiling windows, plants and a lounge chair"),
    ("居住·旋转楼梯", "on a feature spiral staircase"),
    ("居住·阳光房", "in a sunroom lit from three sides"),
    ("居住·壁炉客厅", "in a warm living room with a fireplace"),
    ("居住·木屋阁楼", "in a loft with exposed wooden beams"),
    ("居住·花园门廊", "on an open porch facing the garden"),
    # 餐饮与酒店
    ("餐饮酒店·暖木咖啡馆", "in a cafe with warm wood walls and leather booths"),
    ("餐饮酒店·酒店客房", "in a modern hotel guest room with bedside lamps and padded wall panels"),
    ("餐饮酒店·酒店休息厅", "in a hotel lounge with sofas, side tables and low lamps"),
    ("餐饮酒店·餐厅卡座", "in a restaurant seating area with deep-toned booths and a small table"),
    ("餐饮酒店·鸡尾酒吧", "in a cocktail bar with a long counter, glass racks and a warm light strip"),
    ("餐饮酒店·酒店走廊", "in a hotel corridor with carpet, wall lamps and a run of doors"),
    # 商业零售
    ("商业零售·独立书店", "in an independent bookstore with wooden shelves and reading tables"),
    ("商业零售·花店", "in a street-side flower shop with flowers, plants and a wrapping counter"),
    ("商业零售·唱片店", "in a retro record store with vinyl racks and a listening area"),
    ("商业零售·服装精品店", "in a boutique with clothing racks, a fitting mirror and display stands"),
    ("商业零售·珠宝陈列室", "in a jewelry showroom with glass cases and directional lighting"),
    ("商业零售·现代药店", "in a modern pharmacy with white shelves and clear signage"),
    # 文化艺术
    ("文化艺术·图书馆阅览室", "in a library reading room with long tables, reading lamps and tall shelves"),
    ("文化艺术·白墙美术馆", "in a gallery with white walls, a high ceiling and large artworks"),
    ("文化艺术·博物馆展厅", "in a museum hall with display cases, stone floor and a high ceiling"),
    ("文化艺术·剧院前厅", "in a theatre foyer with stairs, columns and warm pendant lights"),
    ("文化艺术·舞蹈排练室", "in a dance rehearsal room with a full mirror wall, wooden floor and barre"),
    ("文化艺术·陶艺工作室", "in a pottery studio with wheels, wooden racks and half-finished pieces"),
    # 办公工作
    ("办公工作·行政办公室", "in an executive office with a dark desk, file cabinets and a city window view"),
    ("办公工作·玻璃会议室", "in a meeting room with glass partitions, a long table and a display screen"),
    ("办公工作·创意工作室", "in a creative studio with a mood wall, worktables and open shelving"),
    ("办公工作·服装工作室", "in a fashion atelier with dress forms, fabric rolls and a cutting table"),
    ("办公工作·新闻编辑室", "in a newsroom with rows of workstations and screens"),
    ("办公工作·洁净实验室", "in a clean laboratory with pale worktops, glassware and ceiling light panels"),
    ("办公工作·玻璃连廊", "in a glass corridor linking two buildings"),
    # 交通空间
    ("交通空间·车站候车厅", "in a station waiting hall with rows of seats, timetable screens and a high ceiling"),
    ("交通空间·地铁站台", "on a subway platform with screen doors, signage and continuous ceiling lights"),
    ("交通空间·机场休息室", "in an airport lounge with big windows, lounge seats and flight information screens"),
    ("交通空间·列车车厢", "in a passenger train carriage with two rows of seats and continuous windows"),
    ("交通空间·地下停车场", "in an underground car park with concrete columns, parking lines and ceiling light tubes"),
    ("交通空间·电梯厅", "in an elevator lobby with metal doors, stone walls and floor indicators"),
    # 运动康体
    ("运动康体·健身训练室", "in a fitness studio with training machines, mirror walls and a rubber floor"),
    ("运动康体·瑜伽教室", "in a yoga room with wooden floor, mats and soft window light"),
    ("运动康体·室内泳池", "in an indoor pool with pale pool walls, water reflections and high windows"),
    ("运动康体·水疗休息区", "in a spa lounge with recliners, towels and low warm lighting"),
    ("运动康体·运动更衣室", "in a sports locker room with lockers, benches and ceiling lights"),
    ("运动康体·普拉提教室", "in a pilates studio with equipment, floor-to-ceiling windows and pale flooring"),
    # 东方传统
    ("东方传统·新中式茶室", "in a new-Chinese tearoom with wooden lattice, a tea table and white walls"),
    ("东方传统·寺院偏殿", "in a quiet temple side hall with wooden columns, an offering table and dark floor tiles"),
    ("东方传统·传统书斋", "in a traditional study with a desk, scrolls and a wooden curio shelf"),
    ("东方传统·老宅厅堂", "in an old mansion hall with wooden doors, round chairs and old-style lamps"),
    ("东方传统·传统织造坊", "in a traditional weaving workshop with wooden looms, silk threads and cloth"),
    ("东方传统·茶馆内廊", "in a teahouse inner corridor with continuous wooden doors, lanterns and a narrow passage"),
    # 工业功能
    ("工业功能·仓库通道", "in a warehouse aisle with high racks, cartons and industrial ceiling lights"),
    ("工业功能·工厂走道", "on a factory walkway with metal equipment, yellow floor lines and high windows"),
    ("工业功能·机械设备间", "in a machine room with pipes, valves and large equipment"),
    ("工业功能·地下洗衣房", "in a basement laundry with rows of washing machines, folding tables and exposed pipes"),
    ("工业功能·后勤走廊", "in a service corridor with pale walls, push carts and function doors"),
    ("工业功能·玻璃温室", "in an indoor glasshouse with a glass roof, metal frame and dense plants"),
    # 专业特色
    ("专业特色·摄影棚", "in a photo studio with seamless backdrop paper, light stands and monitors"),
    ("专业特色·后台化妆间", "in a backstage dressing room with lit mirrors, clothing racks and makeup tools"),
    ("专业特色·音乐排练室", "in a music rehearsal room with instruments, music stands and sound-absorbing walls"),
    ("专业特色·钟表工坊", "in a clockmaker workshop with small tools, parts drawers and several clocks"),
    ("专业特色·天文观测室", "in an observatory with a large telescope, dome structure and control desk"),
    ("专业特色·档案室", "in an archive room with mobile compact shelving, file boxes and narrow aisles"),
])

SCENE_CORE_POOL = list(SCENE_CORE.keys())
SCENE_INDOOR_POOL = list(SCENE_INDOOR.keys())

SCENE_OUTDOOR = OrderedDict([
    # 半室外 / 过渡空间（28）
    ("半室外·地铁站", "at a subway station entrance"),
    ("半室外·公交车站", "at a bus stop"),
    ("半室外·火车站", "at a train station platform"),
    ("半室外·机场", "at an airport"),
    ("半室外·屋顶花园", "on a rooftop garden"),
    ("半室外·阳台", "on a balcony"),
    ("半室外·露台", "on a terrace"),
    ("半室外·庭院", "in a courtyard"),
    ("半室外·隧道里", "inside a road tunnel"),
    ("半室外·地下通道", "in an underground passage"),
    ("半室外·天桥", "on a pedestrian overpass"),
    ("半室外·湖心亭", "at a pavilion in the middle of a lake"),
    ("半室外·瀑布水帘洞", "behind a waterfall curtain cave"),
    ("半室外·溶洞", "in a karst cave"),
    ("半室外·玻璃栈道", "on a glass skywalk"),
    ("半室外·复古加油站", "at a retro gas station"),
    ("半室外·卡车后斗", "in the back of a pickup truck"),
    ("半室外·消防通道", "on a fire escape stairway"),
    ("半室外·废弃车站", "at an abandoned station"),
    ("半室外·缆车车厢", "inside a cable car cabin"),
    ("半室外·热气球吊篮", "in a hot-air balloon basket"),
    ("半室外·观景缆车", "in a sightseeing cable car"),
    ("半室外·摩天轮轿厢", "inside a ferris wheel cabin"),
    ("半室外·旋转餐厅", "in a revolving restaurant"),
    ("半室外·露天电影", "at an outdoor movie screening"),
    ("半室外·泳池浮排", "on a floating pool raft"),
    ("半室外·温泉池", "in a hot spring pool"),
    ("半室外·滑雪场缆车", "on a ski lift"),
    # 室外（116）
    ("室外·樱花树下", "under cherry blossom trees"),
    ("室外·城市天台", "on a city rooftop"),
    ("室外·海边日落", "at the seaside at sunset"),
    ("室外·森林小径", "on a forest trail"),
    ("室外·古风庭院", "in a classical Chinese courtyard"),
    ("室外·霓虹街道", "on a neon-lit street"),
    ("室外·雨夜街角", "at a rainy night street corner"),
    ("室外·雪景公园", "in a snowy park"),
    ("室外·向日葵花田", "in a sunflower field"),
    ("室外·薰衣草庄园", "at a lavender estate"),
    ("室外·枫叶林", "in a maple forest"),
    ("室外·银杏大道", "on a ginkgo tree avenue"),
    ("室外·竹林幽径", "on a secluded bamboo path"),
    ("室外·湖边栈道", "on a lakeside boardwalk"),
    ("室外·山间溪流", "by a mountain stream"),
    ("室外·沙漠绿洲", "at a desert oasis"),
    ("室外·草原牧场", "on a grassland ranch"),
    ("室外·葡萄园", "in a vineyard"),
    ("室外·茶园", "in a tea plantation"),
    ("室外·稻田", "in a rice paddy field"),
    ("室外·游乐园", "in an amusement park"),
    ("室外·摩天轮下", "beneath a ferris wheel"),
    ("室外·旋转木马前", "in front of a carousel"),
    ("室外·过山车旁", "beside a roller coaster"),
    ("室外·海盗船边", "beside a pirate ship ride"),
    ("室外·码头", "on a dock"),
    ("室外·古镇小巷", "in an old town alley"),
    ("室外·老街区", "on an old district street"),
    ("室外·创意园区", "in a creative park"),
    ("室外·大学校园", "on a university campus"),
    ("室外·操场看台", "on a stadium grandstand"),
    ("室外·篮球场", "on a basketball court"),
    ("室外·网球场", "on a tennis court"),
    ("室外·足球场", "on a football pitch"),
    ("室外·游泳池", "at an outdoor swimming pool"),
    ("室外·沙滩", "on a beach"),
    ("室外·天台", "on a rooftop"),
    ("室外·桥梁上", "on a bridge"),
    ("室外·人行道", "on a sidewalk"),
    ("室外·瀑布前", "in front of a waterfall"),
    ("室外·峡谷边缘", "at the edge of a canyon"),
    ("室外·山顶观景台", "on a mountaintop viewing platform"),
    ("室外·海边悬崖", "on a seaside cliff"),
    ("室外·火山口", "at a volcanic crater"),
    ("室外·热带雨林", "in a tropical rainforest"),
    ("室外·竹林深处", "deep inside a bamboo grove"),
    ("室外·梅花林", "in a plum blossom grove"),
    ("室外·桃花源", "in a peach blossom valley"),
    ("室外·油菜花田", "in a rapeseed flower field"),
    ("室外·薰衣草花海", "in a sea of lavender flowers"),
    ("室外·粉黛乱子草", "in a pink muhly grass field"),
    ("室外·芦苇荡", "in a reed marsh"),
    ("室外·麦田", "in a wheat field"),
    ("室外·荷塘边", "beside a lotus pond"),
    ("室外·莲池栈道", "on a lotus pond boardwalk"),
    ("室外·睡莲池", "at a water lily pond"),
    ("室外·湿地公园", "in a wetland park"),
    ("室外·红树林", "in a mangrove forest"),
    ("室外·苔藓森林", "in a mossy forest"),
    ("室外·云海山巅", "on a peak above a sea of clouds"),
    ("室外·梯田", "on terraced fields"),
    ("室外·茶山", "on tea hills"),
    ("室外·柑橘园", "in a citrus orchard"),
    ("室外·苹果园", "in an apple orchard"),
    ("室外·樱花隧道", "in a cherry blossom tunnel"),
    ("室外·紫藤花廊", "under a wisteria pergola"),
    ("室外·蔷薇花墙", "beside a rose-covered wall"),
    ("室外·绣球花丛", "among hydrangea bushes"),
    ("室外·蓝花楹树下", "under jacaranda trees"),
    ("室外·银杏落叶地", "on ginkgo leaf-covered ground"),
    ("室外·红叶谷", "in a red leaf valley"),
    ("室外·白桦林", "in a birch forest"),
    ("室外·椰林沙滩", "on a palm-lined beach"),
    ("室外·礁石海岸", "on a rocky coast"),
    ("室外·防波堤", "on a breakwater"),
    ("室外·灯塔下", "beneath a lighthouse"),
    ("室外·渔村码头", "at a fishing village pier"),
    ("室外·帆船甲板", "on a sailboat deck"),
    ("室外·游艇船头", "on the bow of a yacht"),
    ("室外·石拱桥", "on a stone arch bridge"),
    ("室外·水车旁", "beside a water wheel"),
    ("室外·溪边石阶", "on stone steps by a creek"),
    ("室外·峡谷栈道", "on a canyon plank walkway"),
    ("室外·悬崖观景台", "on a cliffside viewing platform"),
    ("室外·草原天路", "on a grassland sky road"),
    ("室外·风车群", "among wind turbines"),
    ("室外·向日葵迷宫", "in a sunflower maze"),
    ("室外·郁金香花田", "in a tulip field"),
    ("室外·玫瑰庄园", "in a rose manor garden"),
    ("室外·薰衣草小屋", "by a lavender cottage"),
    ("室外·欧式喷泉", "by a European fountain"),
    ("室外·城堡花园", "in a castle garden"),
    ("室外·迷宫花园", "in a hedge maze garden"),
    ("室外·玫瑰拱门", "under a rose archway"),
    ("室外·公路隔离带", "on a highway median"),
    ("室外·天台水箱旁", "beside a rooftop water tank"),
    ("室外·涂鸦墙", "in front of a graffiti wall"),
    ("室外·集装箱区", "in a shipping container yard"),
    ("室外·旧工厂外景", "outside an old factory"),
    ("室外·铁轨", "on railway tracks"),
    ("室外·小吃街", "on a snack street"),
    ("室外·夜市摊", "at a night market stall"),
    ("室外·糖葫芦摊", "at a candied hawthorn stall"),
    ("室外·棉花糖摊", "at a cotton candy stall"),
    ("室外·气球摊", "at a balloon stall"),
    ("室外·音乐节舞台前", "in front of a music festival stage"),
    ("室外·露营帐篷旁", "beside a camping tent"),
    ("室外·篝火旁", "beside a campfire"),
    ("室外·吊床", "in a hammock"),
    ("室外·野餐布上", "on a picnic blanket"),
    ("室外·房车旁", "beside a camper van"),
    ("室外·雪乡木屋", "by a wooden cabin in a snow village"),
    ("室外·冰湖", "on a frozen lake"),
    ("室外·雾凇林", "in a rime-covered forest"),
    ("室外·雪原", "on a snowfield"),
    ("室外·极光营地", "at an aurora camp"),
])

SCENE_OUTDOOR_POOL = list(SCENE_OUTDOOR.keys())

# ---------------------------------------------------------------------------
# 情趣场景（第三批，来自《Luori-Sunset-场景_情趣场景》40 条）
# 原文是扁平关键词（无 id、无模板），这里只把词条翻成完整的地点短语。
# 键名沿用原文中文，不带「·」前缀，提示词里也不会出现分类符。
# 注意：与本节点「艺术向保护」的负向词（bedroom setting / lingerie / nsfw …）
# 天然对立，构建时会给出提示；要真出这类场景建议把「艺术向保护」关掉。
# ---------------------------------------------------------------------------
SCENE_EROTIC = OrderedDict([
    # 室内（35）
    ("丝绒床榻", "on a velvet daybed draped with smooth fabric"),
    ("丝绸床单", "on rumpled silk bedsheets"),
    ("纱帐内", "behind sheer gauze bed curtains"),
    ("蕾丝床品", "on lace-trimmed bedding"),
    ("毛皮地毯", "on a thick fur rug"),
    ("壁炉地毯", "on a rug in front of a burning fireplace"),
    ("落地镜前", "in front of a tall floor-standing mirror"),
    ("梳妆台前", "at a dressing table with a lit vanity mirror"),
    ("浴室浴缸", "in a bathroom soaking tub"),
    ("淋浴间", "inside a glass shower stall"),
    ("蒸汽氤氲浴室", "in a steam-filled bathroom"),
    ("私家更衣室", "in a private dressing room"),
    ("衣帽间镜面", "in a mirrored walk-in closet"),
    ("沙发靠背", "over the back of a low velvet sofa"),
    ("窗台边", "on a low windowsill by the window"),
    ("酒店套房大床", "on a large bed in a hotel suite"),
    ("情趣圆床", "on a round bed with soft satin covers"),
    ("吊椅", "in a hanging wicker egg chair"),
    ("秋千椅", "on an indoor swing chair"),
    ("贵妃榻", "on a long chaise longue"),
    ("昏暗酒吧卡座", "in a dim bar booth"),
    ("私人包厢", "in a private curtained lounge room"),
    ("KTV包间沙发", "on the sofa of a private karaoke room"),
    ("私人影院躺椅", "on a recliner in a private screening room"),
    ("按摩床", "on a padded massage table"),
    ("桑拿木屋", "in a wooden sauna cabin"),
    ("试衣间", "in a fitting room with a full-length mirror"),
    ("摄影棚私密区", "in a curtained private corner of a photo studio"),
    ("丝绒幕布前", "in front of a velvet curtain backdrop"),
    ("烛光房间", "in a room lit only by candlelight"),
    ("花瓣床", "on a bed strewn with rose petals"),
    ("落地窗城市夜景", "by floor-to-ceiling windows overlooking the city at night"),
    ("镜面天花板房", "in a room with a mirrored ceiling"),
    ("红情调灯光房", "in a room washed in dim red ambient light"),
    ("暖光卧室", "in a bedroom under warm low lamp light"),
    # 半室外 / 过渡空间（5）
    ("温泉私汤", "in a private hot spring bath"),
    ("露天浴池", "in an open-air bathing pool"),
    ("泳池边躺椅", "on a lounger beside a swimming pool"),
    ("私人泳池", "at a private swimming pool"),
    ("阳台夜景", "on a balcony at night with the city lights behind"),
])

SCENE_EROTIC_POOL = list(SCENE_EROTIC.keys())


SCENE_MOOD = OrderedDict([
    ("温馨治愈", "warm and healing mood"),
    ("浪漫唯美", "romantic dreamy mood"),
    ("神秘诡异", "mysterious eerie mood"),
    ("科幻未来", "sci-fi futuristic mood"),
    ("复古怀旧", "retro nostalgic mood"),
    ("清新自然", "fresh natural mood"),
    ("梦幻童话", "dreamy fairytale mood"),
    ("暗黑哥特", "dark gothic mood"),
    ("赛博朋克", "cyberpunk mood"),
    ("蒸汽波", "vaporwave mood"),
    ("废土风", "post-apocalyptic wasteland mood"),
    ("末日感", "doomsday atmosphere"),
    ("乌托邦", "utopian mood"),
    ("反乌托邦", "dystopian mood"),
    ("超现实", "surreal mood"),
    ("极简主义", "minimalist mood"),
    ("极繁主义", "maximalist mood"),
    ("巴洛克", "baroque mood"),
    ("洛可可", "rococo mood"),
    ("新古典", "neoclassical mood"),
    ("印象派", "impressionist mood"),
    ("表现主义", "expressionist mood"),
    ("抽象派", "abstract mood"),
    ("超现实主义", "surrealist mood"),
    ("波普艺术", "pop-art mood"),
    ("电影感", "cinematic mood"),
    ("戏剧感", "theatrical mood"),
    ("舞台感", "stage-like mood"),
    ("MV感", "music-video look"),
    ("广告大片感", "high-fashion editorial look"),
    ("安静孤独", "quiet lonely mood"),
    ("孤独感", "sense of solitude"),
    ("寂寥", "desolate mood"),
    ("空旷寂寥", "vast empty stillness"),
    ("禅意空灵", "zen ethereal mood"),
    ("岁月静好", "peaceful unhurried mood"),
    ("慵懒午后", "lazy afternoon mood"),
    ("松弛日常", "relaxed everyday ease"),
    ("烟火气", "lived-in warmth"),
    ("人间烟火", "everyday human warmth"),
    ("市井气息", "street-market bustle"),
    ("生活感", "slice-of-life feel"),
    ("真实感", "realistic feel"),
    ("纪实感", "documentary feel"),
    ("粗粝质感", "gritty texture"),
    ("精致考究", "refined and meticulous"),
    ("高级感", "high-end editorial feel"),
    ("奢侈感", "luxurious feel"),
    ("名媛感", "socialite elegance"),
    ("贵气", "aristocratic air"),
    ("青春洋溢", "youthful energy"),
    ("朝气蓬勃", "full of vitality"),
    ("元气满满", "cheerful energetic mood"),
    ("活力四射", "vibrant mood"),
    ("热血", "passionate mood"),
    ("忧郁蓝调", "melancholic blue mood"),
    ("淡淡哀愁", "faint sorrow"),
    ("离愁别绪", "parting sorrow"),
    ("思念感", "sense of longing"),
    ("遗憾感", "sense of regret"),
    ("暧昧流动", "ambiguous tension"),
    ("暗流涌动", "subtle undercurrents"),
    ("张力十足", "highly charged tension"),
    ("一触即发", "on the verge of eruption"),
    ("危险气息", "dangerous aura"),
    ("童话美好", "fairytale charm"),
    ("纯真美好", "innocent beauty"),
    ("治愈系", "soothing mood"),
    ("温柔以待", "tender atmosphere"),
    ("岁月温柔", "gentle passage of time"),
    ("未来已来", "near-future mood"),
    ("科技冷感", "cold technological feel"),
    ("机械秩序", "mechanical order"),
    ("数字虚拟", "digital virtual mood"),
    ("赛博迷幻", "cyber psychedelic mood"),
    ("东方意境", "oriental mood"),
    ("留白之美", "beauty of empty space"),
    ("诗意", "poetic mood"),
    ("画意", "painterly mood"),
    ("禅意", "zen mood"),
])

SCENE_MOOD_POOL = list(SCENE_MOOD.keys())

# 兼容用的合并视图（键仍带分类前缀）
LIB_POSES = OrderedDict(
    ("%s·%s" % (cat, name), en)
    for cat, (table, _) in LIB_GROUPS.items()
    for name, en in table.items()
)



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
_add("摄影风格", {"type": "combo", "label": "摄影风格",
                  "options": ["随机", "不指定", "无"] + list(PHOTO_STYLES.keys())})
_add("氛围感觉", {"type": "combo", "label": "氛围感觉",
                  "options": ["随机", "不指定"] + list(SCENE_MOOD.keys())})
_add("配色", {"type": "combo", "label": "配色", "options": ["随机"] + list(PALETTE_BY_ZH.keys())})
_add("技法", {"type": "combo", "label": "技法", "options": ["随机"] + list(TECHNIQUE_BY_ZH.keys())})
_add("面积", {"type": "combo", "label": "面积", "options": ["随机"] + list(SIZES.keys())})
_add("排布", {"type": "combo", "label": "排布", "options": ["随机"] + list(LAYOUTS.keys())})
_add("发光效果", {"type": "combo", "label": "发光效果", "options": ["关闭", "开启", "随机"]})
_add("覆盖形式", {"type": "combo", "label": "覆盖形式", "options": list(COVERAGE_LABELS.keys())})

_add("人物", {"type": "combo", "label": "人物", "options": list(PEOPLE.keys())})
_add("人种", {"type": "combo", "label": "人种", "options": ["随机"] + list(ETHNICITY.keys())})
_add("年龄", {"type": "combo", "label": "年龄", "options": list(AGE_RANGES.keys())})
_add("身材", {"type": "combo", "label": "身材",
              "options": ["不指定", "随机"] + [k for k in BODY_TYPES if k != "不指定"]})
_add("肤色", {"type": "combo", "label": "肤色",
              "options": ["不指定", "随机"] + [k for k in SKIN_TONES if k != "不指定"]})
_add("视角", {"type": "combo", "label": "视角", "options": ["随机"] + list(VIEWS.keys())})
_add("角度", {"type": "combo", "label": "角度", "options": list(ANGLES.keys())})
_add("表情", {"type": "combo", "label": "表情",
              "options": ["随机", "不指定"] + list(EXPRESSIONS.keys())})
# --- 妆发（选项表取自 Luori-Sunset 的 lr 库），每一项都带「随机 / 不指定」 -------
_add("整体妆容预设", {"type": "combo", "label": "整体妆容预设",
                  "options": ["随机", "不指定"] + list(MAKEUP_PRESETS.keys())})
_add("底妆质感", {"type": "combo", "label": "底妆质感",
                "options": ["随机", "不指定"] + list(MAKEUP_BASE.keys())})
_add("眼影色系", {"type": "combo", "label": "眼影色系",
                "options": ["随机", "不指定"] + list(EYESHADOWS.keys())})
_add("发色模式", {"type": "combo", "label": "发色模式",
                "options": ["随机", "不指定"] + list(HAIR_MODES)})
_add("发色色调", {"type": "combo", "label": "发色色调",
                "options": ["随机", "不指定"] + list(HAIR_UNDERTONES.keys())})

_add("服饰", {"type": "combo", "label": "服饰", "options": ["随机"] + list(WARDROBE.keys())})
_add("鞋类", {"type": "combo", "label": "鞋类", "options": ["随机"] + list(SHOES.keys())})
_add("内裤", {"type": "combo", "label": "内裤", "options": ["无", "随机"] + list(PANTS.keys())})
_add("胸罩", {"type": "combo", "label": "胸罩", "options": ["无", "随机"] + list(BRAS.keys())})

_add("姿势", {"type": "combo", "label": "姿势", "options": ["随机"] + list(POSES.keys())})
_add("瑜伽姿势", {"type": "combo", "label": "瑜伽姿势",
              "options": ["随机", "不指定", "无"] + list(YOGA_POSES.keys())})
_add("健身姿势", {"type": "combo", "label": "健身姿势",
              "options": ["随机", "不指定", "无"] + list(FITNESS_POSES.keys())})
_add("体操姿势", {"type": "combo", "label": "体操姿势",
              "options": ["随机", "不指定", "无"] + list(GYMNASTICS_POSES.keys())})
_add("一字马姿势", {"type": "combo", "label": "一字马姿势",
              "options": ["随机", "不指定", "无"] + list(SPLIT_POSES.keys())})
_add("融合姿势", {"type": "combo", "label": "融合姿势",
              "options": ["随机", "不指定"] + list(FUSION_POSES.keys())})
_add("男女性爱姿势", {"type": "combo", "label": "男女性爱姿势",
                "options": ["随机", "不指定"] + list(SEX_POSES.keys())})
_add("自慰姿势", {"type": "combo", "label": "自慰姿势",
              "options": ["随机", "不指定"] + list(MASTURBATION_POSES.keys())})
_add("场景类型", {"type": "combo", "label": "场景类型", "options": ["室内", "室外", "都适用"]})
_add("室内场景", {"type": "combo", "label": "室内场景", "options": ["随机"] + list(INDOOR.keys())})
_add("室外场景", {"type": "combo", "label": "室外场景", "options": ["随机"] + list(OUTDOOR.keys())})
_add("核心场景", {"type": "combo", "label": "核心场景",
                "options": ["随机", "不指定"] + list(SCENE_CORE.keys())})
_add("室内细分", {"type": "combo", "label": "室内细分",
                "options": ["随机", "不指定"] + list(SCENE_INDOOR.keys())})
_add("室外细分", {"type": "combo", "label": "室外细分",
                "options": ["随机", "不指定"] + list(SCENE_OUTDOOR.keys())})
_add("情趣场景", {"type": "combo", "label": "情趣场景",
                "options": ["随机", "不指定"] + list(SCENE_EROTIC.keys())})
_add("道具", {"type": "combo", "label": "道具", "options": ["随机"] + list(PROPS.keys())})

for _r in REGION_NAMES:
    _add("彩绘种类-%s" % _r, {
        "type": "combo",
        "label": "彩绘种类-%s" % _r,
        "options": ["关闭", "随机图案"] + STYLE_LABELS,
        "region": _r,
    })

_add("打光", {"type": "combo", "label": "打光",
              "options": ["随机", "不指定", "无"] + list(LIGHTING_BY_ZH.keys())})
_add("出图类型", {"type": "combo", "label": "出图类型", "options": ["彩绘", "写真"]})
_add("构图尺寸", {"type": "combo", "label": "构图尺寸", "options": list(FRAMES.keys())})
_add("细节密度", {"type": "int", "label": "细节密度", "default": 6, "min": 1, "max": 10})
_add("艺术向保护", {"type": "combo", "label": "艺术向保护", "options": ["开启", "关闭"]})
_add("画质词", {"type": "combo", "label": "画质词", "options": ["开启", "关闭"]})
_add("seed", {"type": "seed", "label": "采样种子", "default": 0})
_add("额外描述", {"type": "text", "label": "额外描述", "default": ""})


# 只给前端面板用的字段：映射到 ComfyUI 为 seed 自动追加的 control_after_generate 控件。
# 选「随机」= 每次执行后前端自动换一个种子，所以同一张图可以连着出不同结果；
# 「固定」= 种子不变（ComfyUI 会命中缓存，同样的图不会重新算）。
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
# 面板分组布局：rows 里每格是 (字段名, 占几列)，整体 4 列网格（每排 4 个控件）
# 每个大项（section）的标题栏都可点击折叠/展开；collapsed 键只表示「默认收起」。
# ---------------------------------------------------------------------------
GRID_COLUMNS = 4


def _paint_rows(names):
    """彩绘种类按「每行 4 个部位」排：16 个部位 = 4 行 × 4 列。

    不足 4 个时把空出来的列分给该行靠前的格子，避免最后一行留白。
    """
    rows = []
    for start in range(0, len(names), GRID_COLUMNS):
        chunk = [("彩绘种类-%s" % name, 1) for name in names[start:start + GRID_COLUMNS]]
        spare = GRID_COLUMNS - len(chunk)
        if spare:
            chunk = [(name, span + (1 if index < spare else 0))
                     for index, (name, span) in enumerate(chunk)]
        rows.append(chunk)
    return rows


SECTIONS = [
    {"id": "style", "title": "主题 · 风格", "rows": [
        [("生成模式", 1), ("随机部位数", 1), ("摄影风格", 1), ("氛围感觉", 1)],
        [("配色", 1), ("技法", 1), ("面积", 1), ("排布", 1)],
    ]},
    {"id": "model", "title": "人物 · MODEL", "rows": [
        [("人物", 1), ("人种", 1), ("年龄", 1), ("身材", 1)],
        [("肤色", 1), ("视角", 1), ("表情", 1), ("整体妆容预设", 1)],
        [("底妆质感", 1), ("眼影色系", 1), ("发色模式", 1), ("发色色调", 1)],
    ]},
    {"id": "wardrobe", "title": "装扮 · WARDROBE", "rows": [
        [("服饰", 1), ("鞋类", 1), ("胸罩", 1), ("内裤", 1)],
    ]},
    {"id": "action", "title": "动作 · 场景", "rows": [
        [("姿势", 1), ("场景类型", 1), ("室内场景", 1), ("室外场景", 1)],
        [("核心场景", 1), ("室内细分", 1), ("室外细分", 1), ("道具", 1)],
        [("瑜伽姿势", 1), ("健身姿势", 1), ("体操姿势", 1), ("一字马姿势", 1)],
    ]},
    {"id": "nsfw", "title": "NSFW · 成人动作", "collapsed": True, "rows": [
        [("情趣场景", 1), ("融合姿势", 1), ("男女性爱姿势", 1), ("自慰姿势", 1)],
    ]},
    {"id": "paint", "title": "彩绘种类 · BODY / PAINT", "rows": _paint_rows(REGION_NAMES)},
    {"id": "extra", "title": "其他参数", "collapsed": True, "rows": [
        [("出图类型", 1), ("打光", 1), ("细节密度", 1), ("构图尺寸", 1)],
        [("艺术向保护", 1), ("画质词", 1), ("发光效果", 1), ("覆盖形式", 1)],
        [("角度", 1), ("seed", 1), ("种子模式", 1), ("额外描述", 1)],
    ]},
]


# 新节点落地时的初始值（前端 onNodeCreated 里套用；比下拉第一项更好用）
INITIAL_OVERRIDES = {
    "随机部位数": 4,
    "人物": "成年女性",
    "表情": "不指定",
    "整体妆容预设": "不指定",
    "底妆质感": "不指定",
    "眼影色系": "不指定",
    "发色模式": "不指定",
    "发色色调": "不指定",
    "服饰": "日常·基础款",
    "鞋类": "尖头高跟鞋",
    "姿势": "自然站立",
    "瑜伽姿势": "不指定",
    "健身姿势": "不指定",
    "体操姿势": "不指定",
    "一字马姿势": "不指定",
    "融合姿势": "不指定",
    "男女性爱姿势": "不指定",
    "自慰姿势": "不指定",
    "核心场景": "不指定",
    "室内细分": "不指定",
    "室外细分": "不指定",
    "情趣场景": "不指定",
    "氛围感觉": "不指定",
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
    frontend = OrderedDict()
    for name, spec in FRONTEND_FIELDS.items():
        frontend[name] = dict(spec)
    return {"fields": fields, "frontendFields": frontend, "sections": SECTIONS,
            "initial": dict(INITIAL_OVERRIDES), "randomRegions": list(RANDOM_REGIONS)}