# -*- coding: utf-8 -*-
"""中国风人体彩绘 · 标签库（纯标准库数据模块，可脱离 ComfyUI 离线单测）

数据源：国风人体彩绘标签库（含道教元素）
每条记录字段：
    zh     —— ComfyUI 下拉里显示的中文标签
    prompt —— 英文提示词片段（只写画面，不写画质/相机）
    note   —— 中文说明 / 坑点（写进「参数说明」输出，不进提示词）
"""

UNSET = "不指定"
RANDOM = "随机"
CUSTOM = "自定义"

# 会参与「随机」抽取的字段里，这两个值表示"不选"
_SKIP = (UNSET, CUSTOM, "", None, "不限")


def _o(zh, prompt, note=""):
    return {"zh": zh, "prompt": prompt, "note": note}


# ---------------------------------------------------------------------------
# 一、载体与定位
# ---------------------------------------------------------------------------
CARRIER = [
    _o("人体彩绘", "body painting, body art, living canvas, washable pigment on skin",
       "以皮肤为画布的可水洗彩绘，区别于永久纹身"),
    _o("人体国画", "Chinese ink painting on the human body, the body as an unrolled scroll",
       "水墨丹青上身：柳叶、桃花、牡丹、梅竹最典型"),
    _o("青花人体彩绘", "blue-and-white porcelain pattern body painting, cobalt brushwork on the back and torso",
       "青花画背部/躯干，视觉冲击最强"),
    _o("人景合一彩绘", "camouflage body painting, the body blending seamlessly into the background",
       "模特轮廓与背景完全重合，需反复调机位"),
    _o("服饰彩绘", "trompe-l'oeil painted clothing, fabric rendered directly on the skin",
       "以颜料代替衣料：旗袍、晚礼服、牛仔质感"),
    _o("面部彩绘", "Chinese face painting, mask-like makeup on the face",
       "戏曲脸谱、额间花钿、面具式彩绘"),
    _o("舞台演绎型", "live body painting demonstration on stage, performance lighting",
       "彩绘过程本身作为演出"),
]

# ---------------------------------------------------------------------------
# 二、部位适配（人体彩绘第一优先级：先定画在哪，再选图案）
# ---------------------------------------------------------------------------
PARTS = [
    _o("颈部", "the neck, the nape and both sides, from the hairline down to the collarbones",
       "细长条状，适合天河带起点、北斗斜线起笔；颈侧皮肤薄、贴近动脉，颜料与清洁都要更温和"),
    _o("肩部", "both shoulders, the deltoid caps and across the scapulae",
       "肩头弧面最耐看，适合蟠桃、莲花、单只仙鹤；肩胛开合会带动图案，宜对称或可变形纹样"),
    _o("背部", "the whole back, from the shoulder blades down to the waist",
       "最完整的大画布，但脊柱两侧肌肉会打断直线，须中轴对称或顺肌理走，忌满铺"),
    _o("腰部", "the waist and the flanks, a band around the hip line",
       "腰线一圈最适合暗八仙散点、璎珞、海水江崖；呼吸起伏大，图案宜松不宜密"),
    _o("腹部", "the abdomen, from the sternum down past the navel",
       "前腹平整但呼吸起伏明显，图案宜疏；脐部少上色，颜料易积在褶皱里"),
    _o("左手臂与手部", "the left arm from shoulder to wrist and the back of the left hand, seen from the left side",
       "单侧上身只画一侧时画面更干净；手臂转动最频繁，细线宜连续，手背只做点睛"),
    _o("右手臂与手部", "the right arm from shoulder to wrist and the back of the right hand, seen from the right side",
       "与左臂对称设计时注意笔势方向；手背面积小、洗手频繁，只做点睛小纹"),
    _o("左大腿与小腿", "the left thigh and calf down to the ankle",
       "大面积上色耗时久，注意模特单腿久站换重心；小腿圆面适合水波、莲瓣"),
    _o("右大腿与小腿", "the right thigh and calf down to the ankle",
       "单腿拍摄时另一侧可留白，画面更利落；脚踝只做收边小纹"),
]

# ---------------------------------------------------------------------------
# 六、国风题材
# ---------------------------------------------------------------------------
GUOFENG = [
    _o("青绿山水",
       "blue-green landscape in the manner of A Thousand Li of Rivers and Mountains, "
       "distant mountains like ink eyebrows, sea of clouds and a hanging waterfall"),
    _o("青花龙纹",
       "cobalt blue-and-white dragon winding along the torso, layered cobalt shading"),
    _o("缠枝莲宝相花",
       "interlocking lotus scrolls and baoxiang floral medallions"),
    _o("牡丹", "peony blossoms used as a single focal point"),
    _o("梅兰竹", "plum blossom, orchid and bamboo in ink wash"),
    _o("锦鲤与荷", "koi fish swimming among lotus leaves"),
    _o("飞天衣带",
       "flying apsara with trailing ribbons, drapery following the arm and shoulder line"),
    _o("旗袍以假乱真",
       "a painted qipao rendered directly on the body, trompe-l'oeil fabric with a high collar and side slits"),
    _o("书法题诗篆印",
       "vertical calligraphic inscription and a small red seal as a punctuation mark",
       "文字、篆刻最容易翻车；建议真人书写或后期贴图，不要让 AI 生成可读文字"),
    _o("云海飞瀑", "rolling sea of clouds with a thin waterfall disappearing into mist"),
]

# ---------------------------------------------------------------------------
# 七、道教元素
# ---------------------------------------------------------------------------
TAOIST_SYMBOL = [
    _o("太极阴阳鱼", "taiji yin-yang symbol placed on the body's central axis"),
    _o("八卦", "bagua eight trigrams arranged in a ring around the shoulders or along the waist"),
    _o("卦爻条带", "trigram lines as a bar-shaped sequence running down the inner arm",
       "爻数极易画错，务必人工核对"),
    _o("四象青龙白虎",
       "Azure Dragon on the left shoulder and White Tiger on the right, facing outward",
       "左青龙右白虎天然对应左右肩臂"),
    _o("二十八星宿", "twenty-eight lunar mansions as a vertical star chart along the spine"),
    _o("北斗七星", "Big Dipper star line running diagonally from the nape to the shoulder blade"),
    _o("七政日月五行", "sun, moon and five planets arranged symmetrically along the chest midline"),
    _o("五色五行", "five elements in five colour zones, each band a different mineral hue"),
    _o("符箓云篆", "Taoist talisman structure, cloud-seal script strokes read as pure graphic rhythm",
       "符文必然出错，只取符头符脚的结构感，不追求可读"),
    _o("寿字纹", "longevity character medallion at the centre of the lower back"),
]

BEAST = [
    _o("仙鹤", "a pair of cranes with spread wings across the scapulae, wings opening as the arms raise"),
    _o("青鸾凤凰", "phoenix with wings spread across the back"),
    _o("白鹿", "a white deer on the flank, antlers curling along the ribs"),
    _o("麒麟", "a qilin stepping along the leg, scales and hooves in fine line"),
    _o("玄龟龟蛇", "black tortoise entwined with a snake, coiling around the waist and abdomen"),
    _o("金乌玉兔", "golden crow and jade rabbit as sun and moon on the left and right shoulders"),
    _o("鲲鹏", "a giant kunpeng filling the whole back, wings turning into cloud"),
]

HERB = [
    _o("灵芝", "lingzhi fungus with layered ruyi-shaped caps"),
    _o("蟠桃", "peaches of immortality at the shoulder"),
    _o("松", "ancient pine with twisted bark across the back"),
    _o("竹", "bamboo growing vertically along the arm, following the muscle"),
    _o("梅", "plum branch across the shoulder and neck"),
    _o("葫芦", "gourd hanging at the flank, echoing the healer's gourd"),
    _o("莲花", "lotus at the shoulder blade and collarbone"),
]

TREASURE = [
    _o("宝剑", "the sword of Lu Dongbin, a slim blade laid along the ribs"),
    _o("芭蕉扇", "Han Zhongli's palm-leaf fan"),
    _o("宝葫芦", "Iron Crutch Li's gourd"),
    _o("玉板", "Cao Guojiu's jade tablet"),
    _o("花篮", "Lan Caihe's flower basket"),
    _o("渔鼓", "Zhang Guolao's fish drum"),
    _o("横笛", "Han Xiangzi's flute"),
    _o("荷花", "He Xiangu's lotus"),
]

LEGEND = [
    _o("朝元图式行列",
       "a grand procession of Taoist deities in imperial robes, eight principal gods flanking the spine, "
       "all gazes converging toward the nape",
       "最能压住场面的道教满背方案；神像只取剪影与衣冠，避免五官变形"),
    _o("八仙过海", "the Eight Immortals crossing the sea, riding waves around the waist and legs"),
    _o("紫气东来", "purple cloud qi flowing from the nape over the shoulders, Laozi departing the pass"),
    _o("麻姑献寿松鹤", "birthday theme of Magu with peach and pine-crane"),
    _o("十洲三岛云海仙山",
       "the ten continents and three isles, blue-green immortal mountains rising from a sea of clouds, "
       "the shoulder blades forming the mountain ridges"),
    _o("天河带", "a ribbon of celestial river and cloud falling from the nape to the waist, following the spine"),
]

COSTUME = [
    _o("云肩", "painted cloud collar draped across the shoulders"),
    _o("璎珞", "beaded yingluo necklace rendered as line work across the chest"),
    _o("飘带", "silk ribbons winding from shoulder to hip"),
    _o("凤冠", "painted phoenix crown with five-colour feathers at the temples"),
    _o("通天冠", "tongtian crown silhouette framing the forehead"),
    _o("道袍鹤氅", "Taoist robe and crane-feather cloak painted onto the body"),
    _o("宝盖", "canopy of jewels and cloud above the shoulder line"),
]

# ---------------------------------------------------------------------------
# 五、色彩体系（皮肤上的国风色）
# ---------------------------------------------------------------------------
PALETTE = [
    _o("青花蓝", "cobalt blue pigment on natural skin, blue-and-white contrast, layered cobalt shading",
       "与肤色对比最强、最上镜；背部青花是经典款"),
    _o("朱砂红", "cinnabar red accents, Chinese red seal-like spots",
       "冲击大，适合点缀与印章，不宜大面积"),
    _o("石青石绿",
       "muted azurite blue and malachite green, desaturated dusty mineral pigment",
       "必须降饱和，否则在皮肤上显荧光"),
    _o("墨黑白描", "ink black line work on bare skin, baimiao outline style",
       "勾线主力色，白描效果最国风"),
    _o("赭石暖调", "ochre and burnt sienna shading that blends with the skin tone",
       "与肤色接近，最适合做过渡与阴影"),
    _o("藤黄泥金", "gamboge yellow with matte gold accents along the pattern edges",
       "金只走线不铺面"),
    _o("五色分区", "five flat colour zones of mineral pigment, each hue kept separate and unblended",
       "适合手臂五段、五行分区"),
]

# ---------------------------------------------------------------------------
# 四、技法
# ---------------------------------------------------------------------------
TECHNIQUE = [
    _o("先铺底色后勾线", "base colour laid down first, fine line work painted over the dried base",
       "标准顺序；底色干透再画细节，避免晕色花画"),
    _o("海绵拍打", "sponge-stippled pigment with a soft grainy edge",
       "铺色均匀、有颗粒感，适合大面积"),
    _o("细笔勾线", "iron-wire fine liner detailing, precise even strokes",
       "国风感来源"),
    _o("分层叠色", "pigment built up in thin translucent layers",
       "少量取料、分层叠加，色泽均匀有层次"),
    _o("晕染过渡", "soft airbrushed gradient blending between mineral colours"),
    _o("泼墨写意", "splashed ink brushwork across the shoulder and back, expressive wet edges",
       "写意感，适合肩背大块面"),
    _o("哑光贴金", "matte gold leaf accents only on garment edges and pattern borders",
       "闪粉过多会变舞台廉价感"),
    _o("定妆加固", "setting spray fixing the paint, especially around the eyes and mouth"),
]

# ---------------------------------------------------------------------------
# 八、构图与人体结构
# ---------------------------------------------------------------------------
COMPOSITION = [
    _o("脊柱中轴对称", "the composition mirrored symmetrically on the spine as central axis",
       "道教图式的天然优势：太极、八卦、朝元行列"),
    _o("顺肌理走", "the pattern following muscle fibres and bone ridges, never fighting the anatomy"),
    _o("随动作变形", "chosen so that the image still reads correctly when the body moves"),
    _o("关节微屈", "elbows, knees and wrists held slightly bent, never locked straight"),
    _o("身体轴线偏转15-30度", "shoulder line and hip line offset by 15 to 30 degrees, body turned three-quarter",
       "正对镜头最平，偏转让体积感立刻出来"),
    _o("人景合一", "the body's silhouette coinciding exactly with the background shapes"),
    _o("局部特写", "tight detail shot of the painted area, brush strokes meeting skin texture"),
]

# ---------------------------------------------------------------------------
# 九、摄影与打光
# ---------------------------------------------------------------------------
LIGHT = [
    _o("柔和散射光", "soft diffused light, no hard shadow across the body's contours"),
    _o("大面积柔光箱", "large softbox lighting from one side with a white reflector fill"),
    _o("单侧柔光加反光板", "single soft key with a subtle rim to separate the body from the background"),
    _o("逆光轮廓", "gentle backlight outlining the silhouette, background slightly brighter than the body"),
]

LENS = [
    _o("85mm f/8", "85mm lens, f/8, whole body sharp"),
    _o("70mm f/11", "70mm lens, f/11, deep focus from head to hip"),
    _o("50mm f/8", "50mm lens, f/8, slight spatial compression"),
    _o("105mm f/11", "105mm lens, f/11, compressed background, clean edges"),
]

WB = [
    _o("中性4500-5000K", "neutral white balance around 4500-5000K, accurate skin and pigment colour"),
    _o("暖调3200-3800K", "warm white balance around 3200-3800K, caramel skin tone"),
    _o("冷调5200-6000K", "cool white balance around 5200-6000K, quiet grey-blue cast"),
]

ANGLE = [
    _o("全身立姿", "full body standing pose, weight on the back leg"),
    _o("半身背视", "three-quarter back view from the waist up"),
    _o("局部特写", "close-up on the painted region, skin texture visible"),
    _o("低角度仰拍", "low angle shot against a plain wall or sky, floor excluded"),
    _o("侧身15-30度", "side-turned pose at 15 to 30 degrees, shoulder and hip offset"),
]

# ---------------------------------------------------------------------------
# 输出控制
# ---------------------------------------------------------------------------
WHITESPACE = [
    _o("留白40%", "bare unpainted skin kept as negative space, roughly forty percent of the body", "推荐配比"),
    _o("留白30%", "bare unpainted skin as negative space, roughly thirty percent of the body"),
    _o("留白50%", "bare unpainted skin dominant, half of the body left unpainted", "最克制、最耐看"),
    _o("留白20%", "paint covering most of the body, only narrow strips of bare skin",
       "克制不足，容易变成满身贴图"),
]

GOLD = [
    _o("金仅走线", "matte gold only on the outlines, never filling an area"),
    _o("不点金", "no gold, pigment only"),
    _o("少量金点缀", "a few matte gold accents at the pattern edges"),
]

TEXT = [
    _o("不生成文字", "no lettering, abstract seal-like marks only at most",
       "最稳；文字交给真人书写或后期贴图"),
    _o("仅印章式小印", "a single small red seal mark, no readable characters"),
    _o("真人书写后期合成", "space left for a hand-painted inscription added in post"),
]

COMPLIANCE = [
    _o("已确认成年授权", "adult model, consensual art project", "已确认模特成年并签署肖像与拍摄授权"),
    _o("未确认", "adult model", "未确认合规信息，提示词仍强制 adult 描述，但发布前必须补齐授权"),
]

QUALITY_TAIL = (
    "professional body art photography, fine brushwork meeting real skin texture, "
    "highly detailed, RAW photo, natural skin pores visible"
)

# ---------------------------------------------------------------------------
# 十、反向标签
# ---------------------------------------------------------------------------
NEGATIVE_BASE = (
    "neon colors, fluorescent cyan, high saturation, heavy glitter, gold glitter, "
    "full-body coverage without bare skin, modern objects, plastic texture, 3D render, cyberpunk, "
    "japanese kimono, torii gate, buddhist statue, bodhisattva, garbled characters, wrong trigram lines, "
    "text watermark, distorted anatomy, extra fingers, frontal symmetric pose, photo studio portrait, "
    "child, teen, minor, deformed face, melted pattern edges, airbrushed plastic skin"
)

NEGATIVE_BY_CARRIER = {
    "人景合一彩绘": "visible outline mismatch, background blur breaking the camouflage",
    "服饰彩绘": "fabric texture, real cloth seams, stitching",
    "青花人体彩绘": "glossy ceramic surface, actual porcelain shards",
    "面部彩绘": "full face mask, heavy theatrical makeup covering the whole face",
}

# ---------------------------------------------------------------------------
# 主体（模特）描述
# ---------------------------------------------------------------------------
SUBJECTS = [
    _o("东方面孔成年女性", "an adult East Asian woman with a natural skin tone, calm expression"),
    _o("东方成年男性", "an adult East Asian man, defined back musculature"),
    _o("中性青年", "an androgynous young adult with a lean athletic physique"),
    _o("只拍背部不露脸", "back view only, face turned away and not visible"),
    _o("皮肤近景纹理", "macro view of skin texture, pores and fine brush strokes"),
]

# 笔画气质（男宜粗犷、女宜纤细）
TONE = [
    _o("女子纤细笔调", "feminine grace, slender delicate brush lines, soft curves",
       "源自「女子柔和宜描绘纤细」的笔调差异"),
    _o("男子粗犷笔调", "masculine build, bold rugged brush strokes, heavy ink",
       "源自「男子阳刚宜笔调粗犷」的笔调差异"),
    _o("中性笔调", "androgynous figure, neutral brush language"),
]

# ---------------------------------------------------------------------------
# 十一、组合模板（一键预设；用户手动改过的字段会覆盖预设）
# ---------------------------------------------------------------------------
PRESETS = {
    CUSTOM: {"_note": "全部手动选择"},
    "满背朝元图式": {
        "载体": "人体国画",
        "部位": "背部",
        "道教图式": "太极阴阳鱼",
        "仙境典故": "朝元图式行列",
        "瑞兽灵禽": "仙鹤",
        "主色": "石青石绿",
        "技法": "细笔勾线",
        "构图": "脊柱中轴对称",
        "金饰": "金仅走线",
        "_extra": (
            "eight trigrams arranged around the shoulder blades, Azure Dragon on the left shoulder, "
            "White Tiger on the right, auspicious clouds and cranes flowing down to the waist, "
            "cinnabar accents at the seals"
        ),
        "_note": "道教满背最强方案：脊柱为中轴，八主神分列两侧，视线汇向颈后",
    },
    "暗八仙腰线": {
        "载体": "人体彩绘",
        "部位": "腰部",
        "暗八仙": "宝剑",
        "植物仙草": "葫芦",
        "主色": "赭石暖调",
        "技法": "分层叠色",
        "构图": "顺肌理走",
        "金饰": "金仅走线",
        "_extra": (
            "the eight treasures of the Eight Immortals scattered along the ribs: sword, palm-leaf fan, "
            "gourd, jade tablet, flower basket, fish drum, flute, lotus, among ruyi clouds and lingzhi, "
            "wave border along the hip line"
        ),
        "_note": "暗八仙占地小、组合随意，最适合沿肋侧散点或做成腰线一圈",
    },
    "肩胛仙鹤太极": {
        "载体": "人体国画",
        "部位": "肩部",
        "道教图式": "太极阴阳鱼",
        "瑞兽灵禽": "仙鹤",
        "植物仙草": "松",
        "主色": "墨黑白描",
        "技法": "晕染过渡",
        "金饰": "金仅走线",
        "构图": "随动作变形",
        "_extra": "a small taiji symbol at the base of the neck, wings opening when the arms raise",
        "_note": "展臂时图案会活过来",
    },
    "青花龙纹躯干": {
        "载体": "青花人体彩绘",
        "部位": "背部",
        "国风题材": "青花龙纹",
        "植物仙草": "莲花",
        "主色": "青花蓝",
        "技法": "分层叠色",
        "构图": "脊柱中轴对称",
        "_extra": "peony blossoms, wave and cliff border at the waist, fine brushwork with layered cobalt",
        "_note": "青花 + 龙纹 + 牡丹是最上镜的组合",
    },
    "面部花钿太极": {
        "载体": "面部彩绘",
        "部位": "不指定",
        "道教图式": "太极阴阳鱼",
        "主色": "朱砂红",
        "技法": "细笔勾线",
        "构图": "局部特写",
        "留白": "留白50%",
        "机位": "局部特写",
        "_extra": "a huadian floral mark between the brows, cloud-seal script lines along the temples, minimal coverage",
        "_note": "面部彩绘的关键是克制：只点睛，不铺面",
    },
    "服饰彩绘旗袍": {
        "载体": "服饰彩绘",
        "部位": "背部",
        "国风题材": "旗袍以假乱真",
        "主色": "青花蓝",
        "技法": "细笔勾线",
        "构图": "身体轴线偏转15-30度",
        "_extra": "high collar, side slits, painted hemline, oil-paper umbrella and round fan as props",
        "_note": "以假乱真靠的是领口、开衩和布纹的准确交代",
    },
}

FIELD_ORDER = [
    "载体", "人物", "笔画气质", "部位",
    "国风题材", "道教图式", "瑞兽灵禽", "植物仙草", "暗八仙", "仙境典故", "衣冠纹样",
    "主色", "技法", "构图",
    "光线", "镜头", "色温", "机位",
    "留白", "金饰", "文字",
]

CATALOGS = {
    "载体": CARRIER,
    "人物": SUBJECTS,
    "笔画气质": TONE,
    "部位": PARTS,
    "国风题材": GUOFENG,
    "道教图式": TAOIST_SYMBOL,
    "瑞兽灵禽": BEAST,
    "植物仙草": HERB,
    "暗八仙": TREASURE,
    "仙境典故": LEGEND,
    "衣冠纹样": COSTUME,
    "主色": PALETTE,
    "技法": TECHNIQUE,
    "构图": COMPOSITION,
    "光线": LIGHT,
    "镜头": LENS,
    "色温": WB,
    "机位": ANGLE,
    "留白": WHITESPACE,
    "金饰": GOLD,
    "文字": TEXT,
    "合规确认": COMPLIANCE,
}
