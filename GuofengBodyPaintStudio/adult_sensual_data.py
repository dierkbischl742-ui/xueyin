# -*- coding: utf-8 -*-
"""成人向 · 特选档数据（默认不启用）

隔离说明
    · 本模块只被「情趣开关 = 开启」这一条路径使用；开关为「关闭」（默认）时
      builder 不会导入本模块，输出的正向 / 负向提示词里不含本文件任何内容。
    · 内容为场景、氛围、光线、强度、道具等氛围向描述，不含露骨画面描写。
    · 想彻底移除成人向内容：删掉本文件，并把节点上的「情趣开关」隐藏即可，
      其余功能不受影响。
"""

from collections import OrderedDict

UNSET = "不指定"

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


# 情趣场景开启时的负向词（保证不露骨、不出现器官特写）
NEGATIVE_SENSUAL_GUARD = (
    "explicit genital detail, exposed nipples, pornography, crude framing, "
    "latex fetish costume, cheap red-light aesthetic, distorted limbs"
)
