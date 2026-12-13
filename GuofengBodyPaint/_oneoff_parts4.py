# -*- coding: utf-8 -*-
"""一次性维护脚本：大腿与小腿再按左右拆开（左大腿/右大腿/左小腿/右小腿）。"""
import io

PATH = r"G:\naiba-chat-2.2.3-beta-windows-x64\workspace\ComfyUI-GuofengBodyPaint\guofeng_data.py"

NEW = '''PARTS = [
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
    _o("左大腿", "the left thigh, flat and broad",
       "大面积平整最好下笔，适合麒麟、锦鲤主段；内侧皮肤嫩、易摩擦，图案宜小"),
    _o("右大腿", "the right thigh, flat and broad",
       "与左腿对称时注意画面重心；久站拍摄注意换重心"),
    _o("左小腿", "the left calf, a rounded volume down to the ankle",
       "圆面适合水波、莲瓣；胫骨正面皮薄贴骨，落笔要轻，脚踝只做收边小纹"),
    _o("右小腿", "the right calf, a rounded volume down to the ankle",
       "单腿特写时另一侧可留白，画面更利落；膝盖后方活动区只做细线"),
]
'''

src = io.open(PATH, encoding="utf-8").read()
start = src.index("PARTS = [")
end = src.index("\n]\n", start) + len("\n]\n")
old = src[start:end]
src = src[:start] + NEW + src[end:]
io.open(PATH, "w", encoding="utf-8", newline="\n").write(src)
print("PARTS: %d 条 -> %d 条" % (old.count('_o("'), NEW.count('_o("')))
