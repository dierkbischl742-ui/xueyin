# -*- coding: utf-8 -*-
"""国风人体彩绘 · Studio —— 数据表（纯标准库，可脱离 ComfyUI 离线单测）

数据来源
    · docs/国风人体彩绘标签库.md（含道教元素）—— 载体 / 部位 / 题材 / 道教图式 /
      瑞兽 / 植物 / 暗八仙 / 仙境典故 / 衣冠 / 配色 / 技法 / 构图 / 摄影打光 / 留白 / 反向词
    · Luori-Sunset-场景_室内.md、Luori-Sunset-场景_室外.md —— 古风室内 17 / 古风室外 33 /
      古风半室外 10，以及现代室内、室外场景
    · Luori-Sunset-场景_氛围感觉.md —— 氛围感觉 80 条（原文自带 1:1 英文片段）
    · Luori-Sunset-场景_情趣场景.md —— 情趣场景 40 条（室内 35 + 半室外 5）
    · 女性造型及姿势.md —— 造型 / 站姿 / 坐姿 / 手部动作 / 情绪姿态

约定
    简单字段用 OrderedDict(中文 -> 英文片段)，键就是下拉里显示的文字；
    多字段（部位、图案）用独立表，提示词由 builder 拼装；
    英文片段只写画面，不写画质与相机参数（那些由「构图 · 摄影」分区负责）。
"""

from collections import OrderedDict

UNSET = "不指定"
RANDOM = "随机"
RANDOM_PATTERN = "随机图案"

# ---------------------------------------------------------------------------
# 一、主题 · 风格
# ---------------------------------------------------------------------------

# 国风流派：决定「这张皮上的画是哪一路笔法」，是最上层的风格开关
SCHOOLS = OrderedDict([
    ("水墨国画", "Chinese ink-wash painting on bare skin, wet ink diffusion, xuan-paper "
                 "tonality translated onto skin, ink bleeding softly at the edges"),
    ("工笔重彩", "gongbi fine-line heavy-colour painting, a precise even outline first, "
                 "then mineral pigment filled flat inside it"),
    ("青绿山水", "blue-green landscape painting, azurite and malachite mountain masses, "
                 "gold hairline outlining the ridges"),
    ("敦煌壁画", "Dunhuang mural painting, weathered mineral palette of ochre, malachite "
                 "and faded vermilion, flat plane layers over a linear drawing"),
    ("青花瓷", "blue-and-white porcelain decoration, cobalt washes from pale to deep, "
               "porcelain brush rhythm with visible brush stops"),
    ("唐代仕女", "Tang dynasty court-lady painting, rounded elegant contour, rich warm colour, "
                 "high chignon and plump graceful silhouette"),
    ("宋院体", "Song academy painting, restrained precise brush, muted colour, quiet elegance"),
    ("白描铁线", "baimiao iron-wire outline only, pure even line work, no shading at all"),
    ("写意泼墨", "xieyi splashed ink, wet expressive strokes, deliberate drips and splatter"),
    ("民间年画", "Chinese folk new-year print, flat bright pigment, bold woodblock contour"),
    ("汉唐壁画", "Han-Tang tomb mural, ochre and malachite on a chalky ground, "
                 "dry fresco surface with fine cracks"),
    ("敦煌飞天", "Dunhuang flying apsara style, weightless ribbon drapery, "
                 "figure lifted off the ground by trailing silk"),
])

# 摄影风格：只取与本题材匹配的一小组（原文 24 条里挑 10 条 + 随机/不指定/无）
PHOTO_STYLES = OrderedDict([
    ("编辑摄影", "editorial photography, art-directed composition, controlled lighting, "
                 "refined styling, restrained palette"),
    ("时尚摄影", "fashion photography, garment silhouettes kept sharp, soft side light, "
                 "precise tailoring"),
    ("电影感摄影", "cinematic photography, layered depth of field, motivated practical light, "
                   "restrained filmic grade"),
    ("艺术摄影", "fine-art photography, concept first, muted restrained palette, "
                 "soft window light, elongated quiet shadow"),
    ("黄金时段摄影", "golden-hour photography, low warm backlight, soft rim light, "
                     "long natural shadows, warm true skin tones"),
    ("黑白摄影", "black and white photography, rich tonal grayscale, fine skin and pigment texture"),
    ("模拟胶片摄影", "35mm analog film look, fine organic grain, gentle highlight roll-off, "
                     "moderate saturation"),
    ("极简摄影", "minimalist photography, generous negative space, one visual centre, "
                 "soft studio light"),
    ("纪实摄影", "documentary photography, natural available light, slightly imperfect framing"),
    ("微距摄影", "macro photography, very close focus, narrow realistic depth of field, "
                 "specular highlights on the pigment film"),
])

# 配色（皮肤上的国风色）
PALETTES = OrderedDict([
    ("青花蓝", "cobalt blue pigment on natural skin, blue-and-white contrast, layered cobalt shading"),
    ("朱砂红", "cinnabar red accents, Chinese red seal-like spots"),
    ("石青石绿", "muted azurite blue and malachite green, desaturated dusty mineral pigment"),
    ("墨黑白描", "ink black line work on bare skin, baimiao outline style"),
    ("赭石暖调", "ochre and burnt sienna shading blended into the skin tone"),
    ("藤黄泥金", "gamboge yellow with matte gold accents along the pattern edges"),
    ("五色分区", "five flat colour zones of mineral pigment, each hue kept separate and unblended"),
])

TECHNIQUES = OrderedDict([
    ("先铺底色后勾线", "base colour laid down first, fine line work painted over the dried base"),
    ("海绵拍打", "sponge-stippled pigment with a soft grainy edge"),
    ("细笔勾线", "iron-wire fine liner detailing, precise even strokes"),
    ("分层叠色", "pigment built up in thin translucent layers"),
    ("晕染过渡", "soft airbrushed gradient blending between mineral colours"),
    ("泼墨写意", "splashed ink brushwork, expressive wet edges"),
    ("哑光贴金", "matte gold leaf accents only on garment edges and pattern borders"),
    ("定妆加固", "setting spray fixing the paint, especially around the eyes and mouth"),
])

SIZES = OrderedDict([
    ("小面积点缀", "a small painted accent"),
    ("中面积", "a medium painted area"),
    ("大面积覆盖", "a large painted area covering most of the selected region"),
])

LAYOUTS = OrderedDict([
    ("顺肌理走", "following muscle fibres and bone ridges"),
    ("脊柱中轴对称", "mirrored symmetrically on the spine as central axis"),
    ("环绕肢体", "wrapping around the limb"),
    ("纵向下行", "arranged vertically along the body"),
    ("横向带状", "arranged as a horizontal band"),
    ("散点疏布", "scattered in loose points across the skin"),
])

# ---------------------------------------------------------------------------
# 二、人物 · MODEL
# ---------------------------------------------------------------------------

SUBJECTS = OrderedDict([
    ("东方面孔成年女性", "an adult East Asian woman with a natural skin tone, calm expression"),
    ("东方成年男性", "an adult East Asian man, defined back musculature"),
    ("中性青年", "an androgynous young adult with a lean athletic physique"),
    ("只拍背部不露脸", "back view only, the face turned away and not visible"),
    ("皮肤近景纹理", "macro view of skin texture, pores and fine brush strokes"),
])

ETHNICITY = OrderedDict([
    ("中国人", "Chinese"),
    ("东亚人", "East Asian"),
    ("东南亚人", "Southeast Asian"),
    ("南亚人", "South Asian"),
    ("白人", "Caucasian"),
    ("黑人", "Black"),
    ("混血", "mixed-race"),
    (UNSET, ""),
])

AGE_RANGES = OrderedDict([
    (UNSET, ""),
    ("18-20", "aged 18 to 20"),
    ("20-30", "aged 20 to 30"),
    ("30-40", "aged 30 to 40"),
    ("40-50", "aged 40 to 50"),
])

BODY_TYPES = OrderedDict([
    (UNSET, ""),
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
    (UNSET, ""),
    ("冷白肤色", "cool-toned porcelain-fair skin"),
    ("暖白肤色", "warm ivory skin"),
    ("自然光肤色", "naturally light, softly glowing skin"),
    ("自然米色肤色", "natural beige skin"),
    ("小麦肤色", "wheat-toned tan skin"),
    ("蜂蜜肤色", "honey-golden skin"),
    ("深棕肤色", "deep brown skin"),
])

VIEWS = OrderedDict([
    (UNSET, ""),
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
])

EXPRESSIONS = OrderedDict([
    ("温柔浅笑", "a gentle faint smile"),
    ("清甜微笑", "a sweet light smile"),
    ("自然放松", "a relaxed natural expression"),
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
    (UNSET, ""),
])

TONES = OrderedDict([
    ("女子纤细笔调", "feminine grace, slender delicate brush lines, soft curves"),
    ("男子粗犷笔调", "masculine build, bold rugged brush strokes, heavy ink"),
    ("中性笔调", "androgynous figure, neutral brush language"),
])

# 国风发型（古装造型的发型部分，单独一个下拉，便于与「发饰」分开调）
HAIRSTYLES = OrderedDict([
    (UNSET, ""),
    ("高髻", "hair built up into a high chignon"),
    ("垂云髻", "hair combed into a soft drooping cloud-shaped bun"),
    ("双环望仙髻", "hair in a pair of looped rings high on the head"),
    ("飞天髻", "hair coiled upward into a flying-apsara style knot"),
    ("单螺髻", "hair twisted into a single spiral shell bun"),
    ("十字髻", "hair crossed at the crown into a cross shape"),
    ("双丫髻", "hair tied into two small side buns"),
    ("盘发簪花", "hair pinned up and dotted with fresh flowers"),
    ("半披半绾", "half the hair pinned up, half falling over the shoulders"),
    ("披发", "long hair worn loose and falling over the back"),
    ("散发微湿", "loose hair with a faint wet sheen"),
    ("束发玉冠", "hair tied back with a jade crown"),
])

HAIR_ORNAMENTS = OrderedDict([
    (UNSET, ""),
    ("步摇", "a buyao hairpin with dangling beads that sway"),
    ("金钗", "a slim gold hairpin"),
    ("玉簪", "a pale jade hair stick"),
    ("绢花", "silk blossoms pinned into the hair"),
    ("珠串", "strands of small pearls along the hairline"),
    ("额饰", "a jewel drop ornament at the centre of the forehead"),
])

MAKEUPS = OrderedDict([
    (UNSET, ""),
    ("素颜裸妆", "barely-there base, natural skin left visible"),
    ("淡扫胭脂", "a light sweep of rouge high on the cheekbones"),
    ("朱唇点绛", "small deep-red lips, the colour concentrated at the centre"),
    ("额间花钿", "a huadian floral mark between the brows"),
    ("斜红醉妆", "Tang-style xiehong rouge strokes at the temples"),
    ("敦煌妆", "Dunhuang inspired makeup, warm ochre around the eyes"),
    ("梅花妆", "a plum blossom mark on the forehead"),
])

EYE_MAKEUPS = OrderedDict([
    (UNSET, ""),
    ("丹凤眼线", "an upward-swept phoenix-tail eyeliner"),
    ("上挑眼线", "a clean lifted eyeliner"),
    ("烟灰晕染", "smoked charcoal shading at the lash line"),
    ("朱砂眼尾", "cinnabar red flicked at the outer eye corners"),
])

LIP_COLORS = OrderedDict([
    (UNSET, ""),
    ("正红", "true red lips"),
    ("豆沙", "muted rose-bean lips"),
    ("朱砂", "cinnabar orange-red lips"),
    ("淡粉", "pale pink lips"),
])

# ---------------------------------------------------------------------------
# 三、装扮 · WARDROBE
# ---------------------------------------------------------------------------

WARDROBE = OrderedDict([
    (UNSET, ""),
    ("无", ""),
    ("汉服·齐胸襦裙", "a Tang-style high-waisted ruqun with a wide sash under the bust"),
    ("汉服·交领襦裙", "a cross-collar ruqun with layered lapels"),
    ("明制马面裙", "a Ming-style mamian skirt with knife pleats"),
    ("宋制褙子", "a Song-style beizi jacket over a slim inner robe"),
    ("唐制齐胸大袖衫", "a Tang court robe with wide sleeves and a high chest band"),
    ("魏晋风大袖衫", "a loose Wei-Jin style robe with flowing wide sleeves"),
    ("旗袍·青花", "a blue-and-white qipao with a high collar and side slits"),
    ("旗袍·织锦", "a brocade qipao with a fitted waist"),
    ("云肩披帛", "a cloud collar over trailing silk ribbons"),
    ("道袍鹤氅", "a Taoist robe with a crane-feather cloak"),
    ("侠客劲装", "a fitted wuxia outfit with a short jacket and waist sash"),
    ("敦煌披纱", "a Dunhuang-style draped gauze wrap"),
    ("泳装·三角比基尼", "classic triangle bikini"),
    ("泳装·挂脖比基尼", "halter-neck bikini"),
    ("泳装·连体泳衣", "one-piece swimsuit"),
    ("内衣·蕾丝套装", "lace-trimmed lingerie set"),
    ("便装·基础款", "a simple loose shirt, knit top and trousers"),
])

SHOES = OrderedDict([
    (UNSET, ""),
    ("绣花布鞋", "embroidered cloth shoes"),
    ("木屐", "wooden clogs"),
    ("尖头高跟鞋", "pointed-toe high heels"),
    ("细跟鞋", "stiletto heels"),
    ("长靴", "tall boots"),
    ("运动鞋", "running shoes"),
    ("光脚", "barefoot"),
])

BRAS = OrderedDict([
    ("无", ""),
    (UNSET, ""),
    ("蕾丝内衣", "a lace-trimmed bra"),
    ("无钢圈软罩杯", "a soft-cup wireless bra"),
    ("无肩带无背带", "a strapless backless bra"),
    ("运动内衣", "a sports bra"),
    ("真丝内衣", "a silk bra"),
])

PANTS = OrderedDict([
    ("无", ""),
    (UNSET, ""),
    ("蕾丝内裤", "lace-trimmed panties"),
    ("真丝内裤", "silk panties"),
    ("蕾丝丁字内裤", "lace thong panties"),
])

ACCESSORIES = OrderedDict([
    (UNSET, ""),
    ("无", ""),
    ("玉镯", "a jade bangle"),
    ("耳珰", "long dangling earrings"),
    ("禁步", "a jade-bead waist pendant"),
    ("香囊", "a small embroidered sachet"),
    ("金锁项圈", "a gold collar necklace"),
])

FABRICS = OrderedDict([
    (UNSET, ""),
    ("真丝", "smooth silk with a soft sheen"),
    ("纱罗", "fine gauze with a slight transparency"),
    ("织锦", "heavy brocade with woven pattern"),
    ("棉麻", "matte cotton-linen"),
    ("薄纱透光", "sheer fabric letting light through"),
])

WEAR_STATES = OrderedDict([
    (UNSET, ""),
    ("整齐", "worn neatly, everything fastened"),
    ("外袍敞开", "the outer robe hanging open"),
    ("披肩滑落", "the shoulder wrap slipping off one shoulder"),
    ("腰束松解", "the waist sash loosened"),
])

# ---------------------------------------------------------------------------
# 四、姿势 · 身段 · 手部 · 道具
# ---------------------------------------------------------------------------

POSES = OrderedDict([
    (UNSET, ""),
    ("自然站立", "standing naturally with feet slightly apart and shoulders relaxed"),
    ("单腿承重", "standing with the weight on one leg, the other leg relaxed"),
    ("侧身回望", "turned to the side with the head looking back over the shoulder"),
    ("双手交握", "hands loosely clasped in front of the body"),
    ("扶墙或栏杆", "resting one hand on a wall or railing"),
    ("迈步前行", "walking forward mid-stride with natural arm swing"),
    ("背对镜头", "seen from behind, head slightly turned to one side"),
    ("正坐", "sitting upright with hands resting on the knees"),
    ("侧坐", "seated sideways with legs together or slightly offset"),
    ("靠椅背", "leaning back in a chair with relaxed shoulders"),
    ("坐在台阶", "sitting on steps with palms resting beside the body"),
    ("俯身交谈", "leaning slightly forward as if in conversation"),
])

GUOFENG_POSES = OrderedDict([
    (UNSET, ""),
    ("执团扇半遮面", "holding a round silk fan so it half covers the face"),
    ("水袖轻扬", "one long water sleeve lifted and floating outward"),
    ("轻提裙裾", "lifting the hem of the skirt lightly with the fingertips"),
    ("拈花回眸", "holding a blossom between two fingers, turning to look back"),
    ("抚琴端坐", "seated upright with both hands on the strings of a zither"),
    ("持伞回望", "holding an oiled-paper umbrella, glancing back"),
    ("舞袖旋转", "mid-turn with sleeves sweeping a wide arc"),
    ("执笔作画", "holding a brush as if painting"),
    ("侧倚阑干", "leaning sideways on a carved railing, head tilted"),
    ("跪坐抚裙", "kneeling with the skirt smoothed over the thighs"),
    ("飞天飘带舒展", "ribbons stretched out to both sides, weightless"),
    ("举袖遮阳", "one sleeve raised to shade the eyes"),
])

HAND_POSES = OrderedDict([
    (UNSET, ""),
    ("兰花指", "fingers held in a soft orchid-finger gesture"),
    ("双手捧物", "both hands cupping an object"),
    ("指尖轻触皮肤", "fingertips resting lightly on the painted skin"),
    ("手抚发丝", "one hand lifting a strand of hair"),
    ("双手背后", "hands clasped behind the back"),
    ("手指交叠", "fingers loosely interlaced"),
])

PROPS = OrderedDict([
    ("无", ""),
    (UNSET, ""),
    ("油纸伞", "holding an oiled-paper umbrella"),
    ("团扇", "holding a round silk fan"),
    ("折扇", "holding a folding fan"),
    ("琵琶", "holding a pipa lute"),
    ("古筝", "standing beside a guzheng zither"),
    ("笛", "holding a bamboo flute"),
    ("洞箫", "holding a vertical xiao flute"),
    ("宝剑", "holding a slim Chinese sword"),
    ("灯笼", "holding a paper lantern"),
    ("香炉", "beside a bronze incense burner"),
    ("书卷", "holding a rolled scroll"),
    ("毛笔", "holding a calligraphy brush"),
    ("花枝", "holding a flowering branch"),
    ("酒盏", "holding a small wine cup"),
    ("铜镜", "holding a bronze mirror"),
])

GAZE = OrderedDict([
    (UNSET, ""),
    ("看向镜头", "eyes meeting the camera directly"),
    ("看向画外", "gaze directed off-frame"),
    ("垂眸", "eyes lowered"),
    ("闭眼", "eyes closed"),
    ("回望肩后", "looking back over the shoulder"),
])

EMOTION_STANCE = OrderedDict([
    (UNSET, ""),
    ("自信", "a confident open stance, shoulders back"),
    ("害羞", "a slightly closed stance, as if withdrawing"),
    ("慵懒", "a languid, unhurried posture"),
    ("克制", "a restrained still posture"),
    ("清冷", "a cool, distant bearing"),
])

BODY_AXIS = OrderedDict([
    (UNSET, ""),
    ("正对镜头", "shoulders square to the camera"),
    ("偏转15度", "the body turned about fifteen degrees from the camera"),
    ("偏转30度", "the body turned about thirty degrees from the camera"),
    ("侧身90度", "in full profile to the camera"),
])

JOINTS = OrderedDict([
    (UNSET, ""),
    ("关节微屈", "elbows, knees and wrists held slightly bent, never locked straight"),
    ("自然放松", "all joints naturally relaxed"),
])

# ---------------------------------------------------------------------------
# 五、国风 · 场景
# ---------------------------------------------------------------------------

SCENE_TYPES = ["国风室内", "国风室外", "国风半室外", "现代室内", "现代室外", UNSET]

GUOFENG_INDOOR = OrderedDict([
    ("茶寮", "in a quiet Chinese tea hut with low wooden tables"),
    ("藏书阁", "inside a timber library pavilion with tall book racks"),
    ("琴房", "in a zither room with a guqin on a low stand"),
    ("棋室", "in a chess room with a board set out on a wooden table"),
    ("书画斋", "in a painting studio with scrolls hanging and ink on the desk"),
    ("香闺", "in a secluded boudoir with carved lattice screens"),
    ("闺房绣楼", "on the upper floor of an embroidered boudoir"),
    ("闺阁窗前", "by the latticed window of a boudoir"),
    ("纱帐床榻", "on a bed enclosed by sheer gauze curtains"),
    ("梳妆台前", "at a wooden dressing table with a mirror"),
    ("铜镜前", "in front of a large bronze mirror"),
    ("金銮殿", "in a golden throne hall with vermilion columns"),
    ("古刹大殿", "in the main hall of an old temple with dark timber columns"),
    ("壁画前", "in front of a faded temple wall painting"),
    ("酒肆二楼", "on the second floor of an old wine house"),
    ("茶楼雅间", "in a private room of a teahouse"),
    ("戏园子", "in an old opera theatre with a raised stage"),
])

GUOFENG_OUTDOOR = OrderedDict([
    ("中式庭院", "in a classical Chinese courtyard"),
    ("假山流水", "beside rockery and a narrow water channel"),
    ("曲水流觞", "at a winding water course laid out for floating cups"),
    ("荷塘月色", "beside a lotus pond under moonlight"),
    ("竹林深处", "deep inside a bamboo grove"),
    ("梅园", "in a plum garden in bloom"),
    ("桃花林", "in a peach blossom grove"),
    ("梨花园", "in a pear blossom garden"),
    ("牡丹园", "in a peony garden"),
    ("芍药圃", "among herbaceous peony beds"),
    ("宫墙红墙", "along a long vermilion palace wall"),
    ("御花园", "in an imperial garden with stone paving"),
    ("石阶御道", "on a wide stone stairway"),
    ("城墙角楼", "on a corner tower of an old city wall"),
    ("城楼飞檐", "against an upturned temple eave silhouette"),
    ("佛塔", "at the foot of a brick pagoda"),
    ("禅院古松", "in a temple courtyard with an old pine"),
    ("道观云海", "in a mountain Taoist temple above a sea of clouds"),
    ("古镇石桥", "on an old stone bridge in a water town"),
    ("青石板巷", "in a narrow flagstone alley"),
    ("乌篷船头", "on the bow of a black-awning boat"),
    ("水乡河道", "on a canal between white-walled houses"),
    ("灯会街市", "in a lantern-festival street"),
    ("打谷场", "on a threshing ground beside straw stacks"),
    ("茅草屋前", "in front of a thatched cottage"),
    ("竹篱笆", "beside a bamboo fence"),
    ("菜畦", "among vegetable beds"),
    ("石磨旁", "beside a stone mill"),
    ("染坊晒布", "in a dye workshop with hanging cloth"),
    ("油纸伞巷", "in an alley hung with oil-paper umbrellas"),
    ("雨打芭蕉", "in the rain beside broad banana leaves"),
    ("芭蕉庭院", "in a courtyard of banana plants"),
    ("梧桐深院", "in a deep courtyard shaded by parasol trees"),
])

GUOFENG_SEMI = OrderedDict([
    ("四合院", "in the courtyard of a traditional quadrangle house"),
    ("回廊", "along a covered wooden cloister"),
    ("水榭", "in a pavilion built over the water"),
    ("亭台楼阁", "among tiered pavilions and towers"),
    ("宫门铜钉", "at a palace gate studded with bronze bosses"),
    ("长廊宫灯", "along a long corridor hung with palace lanterns"),
    ("寺庙廊下", "under the eaves of a temple corridor"),
    ("石窟佛龛", "beside carved niches in a rock-cut cave"),
    ("廊棚下", "under a covered street arcade"),
    ("花灯长廊", "in a corridor strung with flower lanterns"),
])

MODERN_INDOOR = OrderedDict([
    ("书店", "inside a bookstore"),
    ("咖啡厅", "inside a café"),
    ("图书馆", "inside a library"),
    ("美术馆", "inside an art gallery"),
    ("博物馆", "inside a museum"),
    ("酒店套房", "in a hotel suite"),
    ("公寓客厅", "in a living room"),
    ("卧室", "in a bedroom"),
    ("浴室", "in a bathroom"),
    ("摄影棚", "in a photography studio with a seamless backdrop"),
    ("更衣室", "in a dressing room"),
    ("试衣间", "in a fitting room with a full-length mirror"),
    ("舞蹈排练室", "in a dance rehearsal room with a mirror wall"),
    ("服装工作室", "in a fashion atelier"),
    ("新中式茶室", "in a new-Chinese tearoom with wooden lattice"),
    ("老宅厅堂", "in an old mansion hall"),
])

MODERN_OUTDOOR = OrderedDict([
    ("街道巷子", "on a city street or alley"),
    ("公园", "in a public park"),
    ("海边沙滩", "on a beach"),
    ("城市天台", "on a rooftop"),
    ("湖边栈道", "on a lakeside boardwalk"),
    ("森林小径", "on a forest trail"),
    ("花田", "in a flower field"),
    ("校园操场", "on a campus playground"),
    ("夜市摊", "at a night market stall"),
    ("古镇小巷", "in an old-town alley"),
    ("火车站台", "on a railway platform"),
    ("码头", "on a pier"),
    ("雪地", "on snow-covered ground"),
    ("雨夜街角", "at a rainy night street corner"),
    ("向日葵花田", "in a sunflower field"),
    ("银杏大道", "on a ginkgo avenue"),
])

SEASONS = OrderedDict([
    (UNSET, ""),
    ("春", "spring"),
    ("夏", "summer"),
    ("秋", "autumn"),
    ("冬", "winter"),
])

TIMES = OrderedDict([
    (UNSET, ""),
    ("清晨", "early morning"),
    ("上午", "mid-morning"),
    ("正午", "high noon"),
    ("午后", "afternoon"),
    ("黄昏", "dusk"),
    ("日落", "sunset"),
    ("蓝调时刻", "blue hour"),
    ("夜晚", "night"),
    ("深夜", "late night"),
])

WEATHERS = OrderedDict([
    (UNSET, ""),
    ("晴", "clear sky"),
    ("多云", "soft overcast cloud"),
    ("阴", "flat overcast light"),
    ("小雨", "light rain"),
    ("雨后", "after the rain"),
    ("雨夜", "rainy night"),
    ("雾", "drifting mist"),
    ("薄雪", "a light dusting of snow"),
    ("雪", "falling snow"),
    ("风", "a steady wind"),
])

ENV_ELEMENTS = OrderedDict([
    (UNSET, ""),
    ("无", ""),
    ("花瓣飘落", "petals drifting down through the air"),
    ("纱帘飘动", "gauze curtains lifting in the air"),
    ("烛火摇曳", "candle flames swaying"),
    ("香烟缭绕", "incense smoke curling upward"),
    ("落叶", "a few leaves falling"),
    ("水汽氤氲", "steam and water haze in the air"),
    ("细雨", "fine drizzle in the air"),
])

FOREGROUNDS = OrderedDict([
    (UNSET, ""),
    ("无", ""),
    ("纱帘", "a gauze curtain in the foreground"),
    ("花枝", "a flowering branch crossing the foreground"),
    ("门框", "a dark door frame framing the shot"),
    ("竹影", "bamboo shadows across the foreground"),
])

BACKGROUNDS = OrderedDict([
    (UNSET, ""),
    ("虚化", "the background falling away softly"),
    ("留白墙面", "a plain empty wall behind"),
    ("山水远景", "a distant painted-looking landscape behind"),
    ("暗场", "a near-black background"),
])

# ---------------------------------------------------------------------------
# 六、氛围感觉 · MOOD（80 条，原文 1:1 英文片段）
# ---------------------------------------------------------------------------

MOODS = OrderedDict([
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

# 影像质感（原文「影像质感」分组 + 几条摄影向质感）
IMAGE_TEXTURES = OrderedDict([
    (UNSET, ""),
    ("电影感", "cinematic contrast and a filmic grade"),
    ("胶片颗粒", "fine analog grain"),
    ("高清锐利", "crisp high-resolution detail"),
    ("柔焦朦胧", "soft-focus haze"),
    ("高对比", "strong tonal contrast"),
    ("低饱和", "muted low saturation"),
    ("复古褪色", "faded retro colour"),
    ("湿版质感", "wet-plate tonality with soft vignetting"),
])

LIGHT_MOODS = OrderedDict([
    (UNSET, ""),
    ("柔和散射光", "soft diffused light, no hard shadow across the body's contours"),
    ("侧窗光", "single window light from the side"),
    ("逆光轮廓", "gentle backlight outlining the silhouette"),
    ("烛光暖调", "warm candlelight as the only source"),
    ("月光冷调", "cool moonlight"),
    ("烟雨朦胧", "wet hazy light in the rain"),
    ("灯笼暖光", "low warm lantern glow"),
    ("顶光戏剧", "a single overhead source with deep shadows"),
])

WHITE_BALANCE = OrderedDict([
    (UNSET, ""),
    ("中性4500-5000K", "neutral white balance around 4500-5000K, accurate skin and pigment colour"),
    ("暖调3200-3800K", "warm white balance around 3200-3800K, caramel skin tone"),
    ("冷调5200-6000K", "cool white balance around 5200-6000K, quiet grey-blue cast"),
])

CAMERA_LIGHTS = OrderedDict([
    ("柔和散射光", "soft diffused light, no hard shadow across the body's contours"),
    ("大面积柔光箱", "large softbox lighting from one side with a white reflector fill"),
    ("单侧柔光加反光板", "single soft key with a subtle rim to separate the body from the background"),
    ("逆光轮廓", "gentle backlight outlining the silhouette"),
])

CONTRASTS = OrderedDict([
    (UNSET, ""),
    ("柔和低反差", "soft low contrast with open shadows"),
    ("标准反差", "balanced contrast"),
    ("高反差", "high contrast with clipped highlights and deep shadows"),
])

GRAINS = OrderedDict([
    (UNSET, ""),
    ("无颗粒", "clean digital file"),
    ("细颗粒", "fine grain"),
    ("粗颗粒", "coarse grain texture"),
])

# ---------------------------------------------------------------------------
# 七、情趣场景（特选）：40 条地点 + 氛围 / 光线 / 强度
# ---------------------------------------------------------------------------

SENSUAL_SCENES = OrderedDict([
    # 室内 35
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
    # 半室外 5
    ("温泉私汤", "in a private hot spring bath"),
    ("露天浴池", "in an open-air bathing pool"),
    ("泳池边躺椅", "on a lounger beside a swimming pool"),
    ("私人泳池", "at a private swimming pool"),
    ("阳台夜景", "on a balcony at night with the city lights behind"),
])

# 情趣氛围：从 80 条氛围里挑张力向的 8 条，另加「暧昧古风」两条国风专用
SENSUAL_MOODS = OrderedDict([
    (UNSET, ""),
    ("暧昧流动", "ambiguous tension"),
    ("暗流涌动", "subtle undercurrents"),
    ("张力十足", "highly charged tension"),
    ("一触即发", "on the verge of eruption"),
    ("危险气息", "dangerous aura"),
    ("慵懒午后", "lazy afternoon mood"),
    ("温柔以待", "tender atmosphere"),
    ("浪漫唯美", "romantic dreamy mood"),
    ("暧昧古风", "restrained classical intimacy, tension held in the gaze"),
    ("缱绻旖旎", "languid intimate atmosphere, soft and lingering"),
])

SENSUAL_LIGHTS = OrderedDict([
    (UNSET, ""),
    ("烛光暖调", "warm candlelight as the only source"),
    ("红调氛围光", "dim red ambient light"),
    ("暖色灯带", "low warm light strips"),
    ("落地窗城市夜景光", "city night light through floor-to-ceiling glass"),
    ("蒸汽氤氲", "steam haze softening the light"),
    ("月光", "cool moonlight through a lattice window"),
])

SENSUAL_LEVELS = OrderedDict([
    ("轻微", "the sensual setting is only implied, the mood carried by light and fabric"),
    ("中等", "the sensual setting is clearly readable in the frame"),
    ("浓烈", "the sensual setting dominates the frame, fabric and light doing the work"),
])

SENSUAL_PROPS = OrderedDict([
    ("无", ""),
    (UNSET, ""),
    ("丝绸眼罩", "a silk sleep mask held loosely in one hand"),
    ("蕾丝手套", "lace gloves"),
    ("羽毛", "a soft feather resting against the skin"),
    ("蜡烛", "a lit candle on the side"),
    ("花瓣", "rose petals scattered nearby"),
])

PRIVACY = OrderedDict([
    (UNSET, ""),
    ("私密空间", "a clearly private interior space"),
    ("半开放", "a semi-open space with the outside just visible"),
])

FABRIC_FEELS = OrderedDict([
    (UNSET, ""),
    ("丝绸", "smooth silk"),
    ("纱", "sheer gauze"),
    ("蕾丝", "lace"),
    ("毛皮", "soft fur"),
])

# ---------------------------------------------------------------------------
# 八、彩绘种类 · 部位与图案
# ---------------------------------------------------------------------------

# 部位：中文 -> 英文位置短语（左右以人物自身为准）
REGIONS = OrderedDict([
    ("面部", "the face"),
    ("颈部", "the neck"),
    ("肩部", "the shoulders"),
    ("左手臂", "the left arm"),
    ("右手臂", "the right arm"),
    ("左手部", "the back of the left hand"),
    ("右手部", "the back of the right hand"),
    ("胸部", "the chest"),
    ("腹部", "the abdomen"),
    ("腰侧", "the sides of the waist"),
    ("背部", "the whole back"),
    ("左大腿", "the left thigh"),
    ("右大腿", "the right thigh"),
    ("左小腿", "the left calf"),
    ("右小腿", "the right calf"),
    ("脚踝与脚背", "the ankles and the tops of the feet"),
])

REGION_NAMES = list(REGIONS.keys())

# 面部彩绘会盖住五官，属于明确意图，不参与「自动随机部位」
RANDOM_REGIONS = [r for r in REGION_NAMES if r != "面部"]

# 国风图案（每个部位的下拉都用这一张表；提示词 = 图案短语 + 部位短语）
MOTIFS = OrderedDict([
    ("青花龙纹", "a cobalt blue-and-white dragon winding along the surface"),
    ("缠枝莲", "interlocking lotus scrolls"),
    ("宝相花", "baoxiang floral medallions"),
    ("祥云纹", "auspicious cloud scrolls"),
    ("海水江崖", "wave-and-cliff border"),
    ("回纹收边", "a key-fret border"),
    ("卷草纹", "curling grass scrolls"),
    ("如意纹", "ruyi head motifs"),
    ("云肩纹", "a painted cloud collar"),
    ("璎珞纹", "beaded yingluo loops"),
    ("龟背纹", "tortoise-shell hexagon lattice"),
    ("万字纹", "swastika-fret lattice"),
    ("太极图", "a taiji yin-yang symbol"),
    ("八卦环", "eight trigrams arranged in a ring"),
    ("北斗七星", "the Big Dipper star line"),
    ("二十八星宿", "a twenty-eight mansion star chart"),
    ("仙鹤", "cranes with spread wings"),
    ("青鸾凤凰", "a phoenix with wings spread"),
    ("白鹿", "a white deer with curling antlers"),
    ("麒麟", "a qilin in fine line"),
    ("玄龟龟蛇", "a black tortoise entwined with a snake"),
    ("鲲鹏", "a giant kunpeng whose wings turn into cloud"),
    ("灵芝", "lingzhi fungus with layered ruyi caps"),
    ("蟠桃", "peaches of immortality"),
    ("松", "an ancient twisted pine"),
    ("竹", "bamboo growing vertically"),
    ("梅", "a plum branch"),
    ("葫芦", "a hanging gourd"),
    ("莲花", "a lotus in bloom"),
    ("牡丹", "peony blossoms as a single focal point"),
    ("锦鲤", "koi fish among lotus leaves"),
    ("飞天", "a flying apsara with trailing ribbons"),
    ("仕女", "a court lady figure in fine outline"),
    ("山水长卷", "a blue-green landscape unrolling across the surface"),
    ("云海仙山", "immortal mountains rising from a sea of clouds"),
    ("暗八仙散点", "the eight immortal treasures scattered in loose points"),
    ("符箓云篆", "talisman structure and cloud-seal stroke rhythm"),
    ("寿字纹", "a longevity medallion"),
    ("花钿", "a huadian floral mark"),
    ("题诗印章", "a small red seal punctuation mark"),
])

MOTIF_NAMES = list(MOTIFS.keys())

# ---------------------------------------------------------------------------
# 九、国风题材 · 纹样（题材层：讲这张皮上「画的是什么故事」）
# 每条 zh -> (prompt, note)
# ---------------------------------------------------------------------------

GUOFENG_THEMES = OrderedDict([
    ("青绿山水", ("blue-green landscape in the manner of A Thousand Li of Rivers and Mountains, "
                 "distant mountains like ink eyebrows, sea of clouds and a hanging waterfall",
                 "背部整幅最完整；脊柱两侧肌肉会打断直线，须中轴对称")),
    ("青花龙纹", ("cobalt blue-and-white dragon winding along the surface, layered cobalt shading",
                 "与肤色对比最强、最上镜")),
    ("缠枝莲宝相花", ("interlocking lotus scrolls and baoxiang floral medallions", "")),
    ("牡丹", ("peony blossoms used as a single focal point", "")),
    ("梅兰竹", ("plum blossom, orchid and bamboo in ink wash", "")),
    ("锦鲤与荷", ("koi fish swimming among lotus leaves", "")),
    ("飞天衣带", ("flying apsara with trailing ribbons, drapery following the arm and shoulder line",
                 "展臂时飘带会「活」过来")),
    ("旗袍以假乱真", ("a painted qipao rendered directly on the body, trompe-l'oeil fabric with "
                     "a high collar and side slits", "靠领口、开衩、布纹的准确交代")),
    ("书法题诗篆印", ("vertical calligraphic inscription and a small red seal as a punctuation mark",
                     "文字最容易翻车：建议真人书写或后期贴图")),
    ("云海飞瀑", ("rolling sea of clouds with a thin waterfall disappearing into mist", "")),
])

TAOIST_SYMBOLS = OrderedDict([
    ("太极阴阳鱼", ("taiji yin-yang symbol placed on the body's central axis", "")),
    ("八卦", ("bagua eight trigrams arranged in a ring around the shoulders or along the waist", "")),
    ("卦爻条带", ("trigram lines as a bar-shaped sequence running down the inner arm",
                 "爻数极易画错，务必人工核对")),
    ("四象青龙白虎", ("Azure Dragon on the left shoulder and White Tiger on the right, facing outward",
                    "左青龙右白虎天然对应左右肩臂")),
    ("二十八星宿", ("twenty-eight lunar mansions as a vertical star chart along the spine", "")),
    ("北斗七星", ("Big Dipper star line running diagonally from the nape to the shoulder blade", "")),
    ("七政日月五行", ("sun, moon and five planets arranged symmetrically along the chest midline", "")),
    ("五色五行", ("five elements in five colour zones, each band a different mineral hue", "")),
    ("符箓云篆", ("Taoist talisman structure, cloud-seal script strokes read as pure graphic rhythm",
                 "符文必然出错，只取符头符脚的结构感")),
    ("寿字纹", ("longevity medallion at the centre of the lower back", "")),
])

BEASTS = OrderedDict([
    ("仙鹤", ("a pair of cranes with spread wings across the scapulae, wings opening as the arms raise", "")),
    ("青鸾凤凰", ("phoenix with wings spread across the back", "")),
    ("白鹿", ("a white deer on the flank, antlers curling along the ribs", "")),
    ("麒麟", ("a qilin stepping along the leg, scales and hooves in fine line", "")),
    ("玄龟龟蛇", ("black tortoise entwined with a snake, coiling around the waist and abdomen", "")),
    ("金乌玉兔", ("golden crow and jade rabbit as sun and moon on the left and right shoulders", "")),
    ("鲲鹏", ("a giant kunpeng filling the whole back, wings turning into cloud", "")),
])

HERBS = OrderedDict([
    ("灵芝", ("lingzhi fungus with layered ruyi-shaped caps", "")),
    ("蟠桃", ("peaches of immortality at the shoulder", "")),
    ("松", ("ancient pine with twisted bark across the back", "")),
    ("竹", ("bamboo growing vertically along the arm, following the muscle", "")),
    ("梅", ("plum branch across the shoulder and neck", "")),
    ("葫芦", ("gourd hanging at the flank, echoing the healer's gourd", "")),
    ("莲花", ("lotus at the shoulder blade and collarbone", "")),
])

TREASURES = OrderedDict([
    ("宝剑", ("the sword of Lu Dongbin, a slim blade laid along the ribs", "")),
    ("芭蕉扇", ("Han Zhongli's palm-leaf fan", "")),
    ("宝葫芦", ("Iron Crutch Li's gourd", "")),
    ("玉板", ("Cao Guojiu's jade tablet", "")),
    ("花篮", ("Lan Caihe's flower basket", "")),
    ("渔鼓", ("Zhang Guolao's fish drum", "")),
    ("横笛", ("Han Xiangzi's flute", "")),
    ("荷花", ("He Xiangu's lotus", "")),
])

LEGENDS = OrderedDict([
    ("朝元图式行列", ("a grand procession of Taoist deities in imperial robes, eight principal gods "
                   "flanking the spine, all gazes converging toward the nape",
                   "最能压住场面的道教满背方案；神像只取剪影与衣冠")),
    ("八仙过海", ("the Eight Immortals crossing the sea, riding waves around the waist and legs", "")),
    ("紫气东来", ("purple cloud qi flowing from the nape over the shoulders, Laozi departing the pass", "")),
    ("麻姑献寿松鹤", ("birthday theme of Magu with peach and pine-crane", "")),
    ("十洲三岛云海仙山", ("the ten continents and three isles, blue-green immortal mountains rising "
                     "from a sea of clouds, the shoulder blades forming the mountain ridges", "")),
    ("天河带", ("a ribbon of celestial river and cloud falling from the nape to the waist, "
                "following the spine", "")),
])

COSTUMES = OrderedDict([
    ("云肩", ("painted cloud collar draped across the shoulders", "")),
    ("璎珞", ("beaded yingluo necklace rendered as line work across the chest", "")),
    ("飘带", ("silk ribbons winding from shoulder to hip", "")),
    ("凤冠", ("painted phoenix crown with five-colour feathers at the temples", "")),
    ("通天冠", ("tongtian crown silhouette framing the forehead", "")),
    ("道袍鹤氅", ("Taoist robe and crane-feather cloak painted onto the body", "")),
    ("宝盖", ("canopy of jewels and cloud above the shoulder line", "")),
])

# 构图与人体结构
COMPOSITIONS = OrderedDict([
    (UNSET, ""),
    ("脊柱中轴对称", "the composition mirrored symmetrically on the spine as central axis"),
    ("顺肌理走", "the pattern following muscle fibres and bone ridges, never fighting the anatomy"),
    ("随动作变形", "chosen so that the image still reads correctly when the body moves"),
    ("身体轴线偏转15-30度", "shoulder line and hip line offset by 15 to 30 degrees"),
    ("人景合一", "the body's silhouette coinciding exactly with the background shapes"),
    ("局部特写", "tight detail shot of the painted area, brush strokes meeting skin texture"),
])

WHITESPACE = OrderedDict([
    ("留白20%", "paint covering most of the body, only narrow strips of bare skin"),
    ("留白30%", "bare unpainted skin as negative space, roughly thirty percent of the body"),
    ("留白40%", "bare unpainted skin kept as negative space, roughly forty percent of the body"),
    ("留白50%", "bare unpainted skin dominant, half of the body left unpainted"),
])

GOLD = OrderedDict([
    ("金仅走线", "matte gold only on the outlines, never filling an area"),
    ("少量金点缀", "a few matte gold accents at the pattern edges"),
    ("不点金", "no gold, pigment only"),
])

TEXTS = OrderedDict([
    ("不生成文字", "no lettering, abstract seal-like marks only at most"),
    ("仅印章式小印", "a single small red seal mark, no readable characters"),
    ("真人书写后期合成", "space left for a hand-painted inscription added in post"),
])

ANGLES = OrderedDict([
    (UNSET, ""),
    ("上仰 5 度", "the camera tilted up about five degrees"),
    ("上仰 8 度", "the camera tilted up about eight degrees"),
    ("上仰 15 度", "the camera tilted up about fifteen degrees"),
    ("平视 0 度", "the camera held level, not tilted up or down"),
    ("下俯 30 度", "the camera tilted down about thirty degrees"),
    ("下俯 40 度", "the camera tilted down about forty degrees"),
    ("下俯 55 度", "the camera tilted down about fifty-five degrees"),
])

CAMERA_ANGLES = OrderedDict([
    (UNSET, ""),
    ("全身立姿", "full body standing pose, weight on the back leg"),
    ("半身背视", "three-quarter back view from the waist up"),
    ("局部特写", "close-up on the painted region, skin texture visible"),
    ("低角度仰拍", "low angle shot against a plain wall or sky, floor excluded"),
    ("侧身15-30度", "side-turned pose at 15 to 30 degrees, shoulder and hip offset"),
])

LENSES = OrderedDict([
    (UNSET, ""),
    (UNSET, ""),
    ("85mm f/8", "85mm lens, f/8, whole body sharp"),
    ("70mm f/11", "70mm lens, f/11, deep focus from head to hip"),
    ("50mm f/8", "50mm lens, f/8, slight spatial compression"),
    ("105mm f/11", "105mm lens, f/11, compressed background, clean edges"),
])

FRAMES = OrderedDict([
    ("跟随预设", ("", None)),
    ("2:3竖构图", ("a vertical 2:3 frame", "1024x1536")),
    ("3:4竖构图", ("a vertical 3:4 frame", "1152x1536")),
    ("4:5竖构图", ("a vertical 4:5 frame", "1224x1536")),
    ("9:16竖构图", ("a tall vertical 9:16 frame", "864x1536")),
    ("1:1方形构图", ("a square 1:1 frame", "1024x1024")),
    ("3:2横构图", ("a horizontal 3:2 frame", "1536x1024")),
    ("16:9横构图", ("a wide 16:9 frame", "1536x864")),
])

# ---------------------------------------------------------------------------
# 十、输出控制
# ---------------------------------------------------------------------------

OUTPUT_TYPES = OrderedDict([
    ("彩绘", ""),
    ("写真", ""),
])

CARRIERS = OrderedDict([
    ("人体彩绘", "body painting, body art, living canvas, washable pigment on skin"),
    ("人体国画", "Chinese ink painting on the human body, the body as an unrolled scroll"),
    ("青花人体彩绘", "blue-and-white porcelain pattern body painting, cobalt brushwork on the back and torso"),
    ("人景合一彩绘", "camouflage body painting, the body blending seamlessly into the background"),
    ("服饰彩绘", "trompe-l'oeil painted clothing, fabric rendered directly on the skin"),
    ("面部彩绘", "Chinese face painting, mask-like makeup on the face"),
])

QUALITY_TAIL = ("professional body art photography, fine brushwork meeting real skin texture, "
                "highly detailed, natural skin pores visible")

NEGATIVE_BASE = (
    "neon colors, fluorescent cyan, high saturation, heavy glitter, gold glitter, "
    "full-body coverage without bare skin, modern objects, plastic texture, 3D render, cyberpunk, "
    "japanese kimono, torii gate, buddhist statue, bodhisattva, garbled characters, "
    "wrong trigram lines, text watermark, distorted anatomy, extra fingers, "
    "frontal symmetric pose, photo studio portrait, child, teen, minor, deformed face, "
    "melted pattern edges, airbrushed plastic skin, blurry brush strokes, "
    "misplaced pattern across the wrong body part"
)

# ---------------------------------------------------------------------------
# 「出图类型 = 写真」专用：完全不提人体彩绘
# ---------------------------------------------------------------------------
PHOTO_MODE_NOTE = ("写真模式：载体 / 部位 × 图案 / 题材层 / 配色技法 / 留白金饰文字 / 构图 全部不参与，"
                   "负向改为「无彩绘」专用词；要画图案请把「出图类型」切回彩绘。")

PHOTO_QUALITY_TAIL = (
    "professional portrait photography, clean bare skin with natural complexion, "
    "highly detailed, real skin pores visible, sharp focus on the face, honest colour"
)

PHOTO_NEGATIVE_BASE = (
    "body paint, painted skin, pigment on skin, oil paint strokes, brush marks, "
    "tattoo, sticker, decal, watermark, text, logo, neon colors, high saturation, "
    "plastic skin, wax figure look, 3D render, CGI, anime, illustration, "
    "distorted anatomy, extra fingers, deformed face, blurry, low resolution, "
    "child, teen, minor"
)

# 写真题材里，这些彩绘专属下拉不参与出词（build 时会写进「参数说明」）
PHOTO_IGNORED_FIELDS = (
    "载体", "覆盖形式", "发光效果", "面积", "排布", "配色", "技法", "构图", "留白", "金饰", "文字",
    "生成模式", "随机部位数",
    "国风题材", "道教图式", "瑞兽灵禽", "植物仙草", "暗八仙", "仙境典故", "衣冠纹样",
)

# 「艺术向保护」开启时追加的负向词（不开情趣场景时才加）
NEGATIVE_ART_GUARD = (
    "lingerie, bedroom setting, explicit nudity, spread legs, sexual act, "
    "provocative pose, cropped nudity"
)

# 情趣场景开启时的负向词（保证不露骨、不出现器官特写）
NEGATIVE_SENSUAL_GUARD = (
    "explicit genital detail, exposed nipples, pornography, crude framing, "
    "latex fetish costume, cheap red-light aesthetic, distorted limbs"
)

NEGATIVE_BY_CARRIER = {
    "人景合一彩绘": "visible outline mismatch, background blur breaking the camouflage",
    "服饰彩绘": "fabric texture, real cloth seams, stitching",
    "青花人体彩绘": "glossy ceramic surface, actual porcelain shards",
    "面部彩绘": "full face mask, heavy theatrical makeup covering the whole face",
}

COMPLIANCE = OrderedDict([
    ("已确认成年授权", "adult model, consensual art project"),
    ("未确认", "adult model"),
])


# ---------------------------------------------------------------------------
# 十二、动作姿势库（按体位单独分类：健身 / 体操 / 一字马 / 融合）
# 来源：用户上传的四份姿势清单（健身 35 / 体操 30 / 一字马 16 / 融合 33 体式 × 3）
# 英文片段承自 ComfyUI-BodyPaintStudio 的同一批清单，逐条对应，未新增名字。
# ---------------------------------------------------------------------------

POSES_FITNESS = OrderedDict([
    ('卧推', 'lying on a bench pressing a barbell up from the chest'),
    ('弓步转体', 'a lunge with the torso twisting over the front leg'),
    ('蹲到底', 'a full-depth squat taken all the way down'),
    ('钻石俯卧撑', 'diamond push-ups with the hands close together under the chest'),
    ('平板支撑', 'a forearm plank held with the body in one straight line'),
    ('罗马硬拉', 'a romanian deadlift, hinging at the hips with the bar close to the legs'),
    ('双杠臂屈伸', 'dips on parallel bars with the elbows bending behind the body'),
    ('俯卧撑', 'push-ups in a straight plank with the elbows tracking back'),
    ('壶铃深蹲', 'a squat holding a kettlebell at the chest'),
    ('悬垂举腿', 'hanging from a bar with both legs raised in front'),
    ('硬拉', 'a conventional deadlift lifting the bar from the floor'),
    ('壶铃摆荡', 'a kettlebell swing hiking the bell back then driving the hips forward'),
    ('卷腹', 'crunches with the shoulder blades lifting off the floor'),
    ('杯式深蹲', 'a goblet squat holding a weight at the chest'),
    ('硬拉锁定', 'a deadlift at lockout, standing tall with the bar at the hips'),
    ('侧平板', 'a side plank propped on one forearm with the body in one line'),
    ('臀推', 'a hip thrust with the upper back on a bench and the hips driven up'),
    ('相扑深蹲', 'a sumo squat with the feet wide and the toes turned out'),
    ('臀桥', 'a glute bridge lying on the floor with the hips lifted'),
    ('杠铃臀桥', 'a barbell glute bridge with the bar across the hips'),
    ('单臂划船', 'a one-arm row with the torso hinged over and the elbow driving back'),
    ('顶峰臀桥', 'a glute bridge held at the very top with the hips fully extended'),
    ('站姿推举', 'a standing overhead press driving the bar straight up'),
    ('深蹲', 'a barbell back squat with the hips sitting down between the heels'),
    ('箭步蹲', 'a forward lunge with both knees bent to ninety degrees'),
    ('保加利亚提膝', 'a bulgarian split squat with the back foot elevated, finishing in a knee raise'),
    ('站姿硬拉', "a standing deadlift with the bar hanging at arm's length"),
    ('引体向上', 'pull-ups hanging from a bar with the chin rising to it'),
    ('两头起', 'a v-up crunch bringing the hands and feet together above the hips'),
    ('单腿硬拉', 'a single-leg deadlift hinging forward with one leg lifted behind'),
    ('俄罗斯转体', 'russian twists seated with the torso rotating side to side'),
    ('保加利亚蹲', 'a bulgarian split squat with the back foot on a bench'),
    ('俯身划船', 'a bent-over barbell row with the torso hinged forward'),
    ('山羊挺身', 'a back extension arched over a bench'),
    ('单腿蹲', 'a pistol squat down on one leg with the other held out in front'),
])

POSES_GYMNASTICS = OrderedDict([
    ('团后两周', 'a double back tuck, both knees tucked to the chest through two rotations'),
    ('下桥', 'a back bridge with hands and feet planted and the body arched over'),
    ('前团两周', 'a double front tuck rotating forward with both knees tucked'),
    ('前手翻', 'a front handspring over one hand into a landing'),
    ('倒立转体', 'a pirouette in a handstand, turning while straight upside down'),
    ('倒立', 'a straight handstand, body vertical over both hands'),
    ('劈叉跳', 'a split jump with both legs opening wide in the air'),
    ('屈体前空翻', 'a piked front flip with the body folded at the hips'),
    ('托马斯', 'a thomas flair, legs circling around the body on the hands'),
    ('腹弹背撑', 'a stomach bounce into a back support on the hands'),
    ('羊跳', 'a sheep jump with the back arched and the heels drawn toward the head'),
    ('慢起手倒立', 'a press to handstand, lifting the legs slowly to vertical'),
    ('挺身跳', 'an arched jump with the chest opened and the legs trailing'),
    ('侧手翻', 'a cartwheel over one hand to the side'),
    ('结环跳', 'a ring jump with the back arched and the feet drawn toward the head'),
    ('头手翻', 'a headspring rolling over the head onto the hands'),
    ('控桥', 'a bridge held still with the body arched and the arms straight'),
    ('肩肘倒立', 'a shoulder-elbow stand with the body vertical over the upper back'),
    ('踺子后翻', 'a round-off into a back tuck'),
    ('屈前两周', 'a double front pike rotating forward with the body folded'),
    ('后桥转体', 'a back bridge twisting to one side'),
    ('单腿平衡', 'a single-leg balance held still on one foot'),
    ('团身空翻', 'a tucked flip with both knees drawn to the chest'),
    ('分腿前翻', 'a straddle front rotation with the legs opened wide'),
    ('后手翻', 'a back handspring onto the hands and over'),
    ('燕式平衡', 'an arabesque, standing on one leg with the other lifted high behind and the torso level'),
    ('旋子转体', 'a butterfly twist, spinning horizontally through the air'),
    ('侧空翻', 'an aerial cartwheel, a no-hands side flip'),
    ('直体后空翻', 'a layout back flip with the body kept straight'),
    ('直体侧空', 'a layout side flip with the body kept straight'),
])

POSES_SPLIT = OrderedDict([
    ('空中一字马', 'an aerial split with both legs opened wide in the air'),
    ('对墙竖叉左', 'a front split with the left leg forward, using the wall for support'),
    ('竖叉左前', 'a full front split with the left leg forward and the right leg straight back'),
    ('俯卧横叉', 'a middle split lying face down with both legs opened to the sides'),
    ('蹬墙一字马', 'a split driven up against the wall'),
    ('仰卧竖叉左', 'a supine front split with the left leg lifted straight overhead'),
    ('蹬墙一字马左', 'a split pressed against the wall with the left leg leading'),
    ('坐地横叉', 'a seated middle split with both legs opened wide on the floor'),
    ('对墙横叉', 'a middle split taken against the wall'),
    ('对墙竖叉右', 'a front split with the right leg forward, using the wall for support'),
    ('竖叉右前', 'a full front split with the right leg forward and the left leg straight back'),
    ('站立一字马', 'a standing split with one leg lifted high and the torso folding toward it'),
    ('单腿站立劈叉', 'a one-leg standing split, supporting on one foot with the other raised straight up'),
    ('倒立一字马', 'a split held upside down in a handstand'),
    ('站立一字马右', 'a standing split with the right leg lifted high'),
    ('仰卧竖叉右', 'a supine front split with the right leg lifted straight overhead'),
])

FUSION_ACTS = OrderedDict([
    ('阴道', "with a man's erect penis fully inserted into her vagina"),
    ('阴道深处', "with a man's erect penis driven deep into her vagina, its tip pressed against her cervix"),
    ('肛门', "with a man's erect penis fully inserted into her anus"),
])

# 融合姿势：体式名 -> 体式英文（插入方式在 builder 里按情趣开关决定是否拼上）
FUSION_POSE_EN = OrderedDict([
    ('仰卧竖叉右', 'a supine front split with the right leg lifted straight overhead'),
    ('仰卧竖叉左', 'a supine front split with the left leg lifted straight overhead'),
    ('竖叉右前', 'a full front split with the right leg forward and the left leg straight back'),
    ('竖叉左前', 'a full front split with the left leg forward and the right leg straight back'),
    ('空中一字马', 'an aerial split with both legs opened wide in the air'),
    ('坐地横叉', 'a seated middle split with both legs opened wide on the floor'),
    ('对墙横叉', 'a middle split taken against the wall'),
    ('倒立一字马', 'a split held upside down in a handstand'),
    ('蹬墙一字马', 'a split driven up against the wall'),
    ('蹬墙一字马左', 'a split pressed against the wall with the left leg leading'),
    ('单腿站立劈叉', 'a one-leg standing split, supporting on one foot with the other raised straight up'),
    ('劈叉跳', 'a split jump with both legs opening wide in the air'),
    ('深蹲', 'a barbell back squat with the hips sitting down between the heels'),
    ('相扑深蹲', 'a sumo squat with the feet wide and the toes turned out'),
    ('保加利亚蹲', 'a bulgarian split squat with the back foot on a bench'),
    ('保加利亚提膝', 'a bulgarian split squat with the back foot elevated, finishing in a knee raise'),
    ('站姿硬拉', "a standing deadlift with the bar hanging at arm's length"),
    ('俯身划船', 'a bent-over barbell row with the torso hinged forward'),
    ('平板支撑', 'a forearm plank held with the body in one straight line'),
    ('顶峰臀桥', 'a glute bridge held at the very top with the hips fully extended'),
    ('控桥', 'a bridge held still with the body arched and the arms straight'),
    ('轮式', 'wheel pose, lying back with hands and feet planted and the whole body arched'),
    ('桥式', 'bridge pose, lying on the back with feet planted and the hips lifted'),
    ('燕式平衡', 'an arabesque, standing on one leg with the other lifted high behind and the torso level'),
    ('乌鸦式', 'crow pose, both hands planted with the knees resting on the upper arms and the heels lifted'),
    ('鱼式', 'fish pose, lying back with the chest arched high and the head dropped back'),
    ('鹰式', 'eagle pose, standing on one leg with the other wrapped around it and both arms interlocked in front'),
    ('鸽王式', 'pigeon pose, one leg folded in front, the other bent up behind and caught by the hand, chest lifted'),
    ('犁式', 'plow pose, lying on the back with both legs carried over the head to the floor behind'),
    ('束角式', 'bound angle pose, seated with the soles of the feet together and the knees falling open'),
    ('蜥蜴式', 'lizard pose, front leg in a deep lunge with the back knee down and both hands on the mat'),
    ('舞王式', 'dancer pose, standing on one leg with the other bent up behind and caught by the same-side hand'),
    ('托马斯', 'a thomas flair, legs circling around the body on the hands'),
])

POSES_FUSION = OrderedDict()
for _pose in FUSION_POSE_EN:
    for _act in FUSION_ACTS:
        POSES_FUSION['%s·%s' % (_pose, _act)] = (FUSION_POSE_EN[_pose], FUSION_ACTS[_act])

# ---------------------------------------------------------------------------
# 十一、组合方案（一键预设；只覆盖「用户没改过」的字段）
# ---------------------------------------------------------------------------

CUSTOM = "自定义"

PRESETS = {
    CUSTOM: {"_note": "全部手动选择"},
    "满背朝元图式": {
        "国风流派": "工笔重彩",
        "场景类型": "国风室内",
        "国风室内": "古刹大殿",
        "氛围感觉": "神秘诡异",
        "配色": "石青石绿",
        "技法": "细笔勾线",
        "排布": "脊柱中轴对称",
        "彩绘种类-背部": "太极图",
        "道教图式": "太极阴阳鱼",
        "仙境典故": "朝元图式行列",
        "瑞兽灵禽": "仙鹤",
        "金饰": "金仅走线",
        "_extra": ("eight trigrams arranged around the shoulder blades, Azure Dragon on the left "
                   "shoulder, White Tiger on the right, auspicious clouds and cranes flowing down "
                   "to the waist, cinnabar accents at the seals"),
        "_note": "道教满背最强方案：脊柱为中轴，八主神分列两侧，视线汇向颈后",
    },
    "青花龙纹躯干": {
        "国风流派": "青花瓷",
        "场景类型": "国风室内",
        "国风室内": "茶寮",
        "氛围感觉": "东方意境",
        "配色": "青花蓝",
        "技法": "分层叠色",
        "排布": "脊柱中轴对称",
        "彩绘种类-背部": "青花龙纹",
        "国风题材": "青花龙纹",
        "植物仙草": "莲花",
        "_extra": "peony blossoms, wave and cliff border at the waist, layered cobalt brushwork",
        "_note": "青花 + 龙纹 + 牡丹是最上镜的组合",
    },
    "竹林水墨仙子": {
        "国风流派": "水墨国画",
        "场景类型": "国风室外",
        "国风室外": "竹林深处",
        "时间": "清晨",
        "氛围感觉": "禅意空灵",
        "氛围辅": "诗意",
        "光线氛围": "柔和散射光",
        "配色": "墨黑白描",
        "技法": "泼墨写意",
        "留白": "留白50%",
        "服饰": "魏晋风大袖衫",
        "国风身段": "水袖轻扬",
        "彩绘种类-肩部": "竹",
        "彩绘种类-背部": "山水长卷",
        "_extra": "ink mist between bamboo culms, pale wash dissolving into bare skin",
        "_note": "水墨要「留白」，皮肤本身就是宣纸；别把整片背涂满",
    },
    "宫墙烛影": {
        "国风流派": "唐代仕女",
        "场景类型": "国风半室外",
        "国风半室外": "长廊宫灯",
        "时间": "夜晚",
        "氛围感觉": "暧昧流动",
        "光线氛围": "灯笼暖光",
        "配色": "朱砂红",
        "技法": "细笔勾线",
        "服饰": "唐制齐胸大袖衫",
        "服饰状态": "披肩滑落",
        "发式": "高髻",
        "发饰": "步摇",
        "妆容": "额间花钿",
        "_extra": "warm lantern light raking across painted cinnabar line work",
        "_note": "宫墙红与朱砂同调时，靠明度差把图案从背景里提出来",
    },
    "梳妆铜镜": {
        "国风流派": "工笔重彩",
        "场景类型": "国风室内",
        "国风室内": "铜镜前",
        "氛围感觉": "复古怀旧",
        "服饰": "汉服·交领襦裙",
        "配饰": "玉镯",
        "彩绘种类-面部": "花钿",
        "彩绘种类-颈部": "祥云纹",
        "留白": "留白50%",
        "_extra": "candlelit dressing table, mirror catching the painted line of the neck",
        "_note": "面部彩绘只点睛，别铺面",
    },
    "敦煌飞天": {
        "国风流派": "敦煌飞天",
        "场景类型": "国风室内",
        "国风室内": "壁画前",
        "氛围感觉": "神秘诡异",
        "配色": "赭石暖调",
        "技法": "晕染过渡",
        "服饰": "敦煌披纱",
        "国风身段": "飞天飘带舒展",
        "彩绘种类-左手臂": "飞天",
        "彩绘种类-背部": "云海仙山",
        "_extra": "faded mineral pigment, dried plaster texture, ribbons lifting the figure",
        "_note": "敦煌色必须降饱和，否则在皮肤上会显荧光",
    },
    "情趣·烛光卧室（特选）": {
        "情趣开关": "开启",
        "情趣场景": "烛光房间",
        "情趣氛围": "缱绻旖旎",
        "情趣光线": "烛光暖调",
        "情趣强度": "中等",
        "服饰": "内衣·蕾丝套装",
        "衣料": "薄纱透光",
        "氛围感觉": "浪漫唯美",
        "艺术向保护": "关闭",
        "_extra": "sheer fabric catching candle light, painted line work continuing under the cloth",
        "_note": "情趣场景属于特选档：艺术向保护已自动降级，负向只保留「不露骨」底线",
    },
}