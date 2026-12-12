# -*- coding: utf-8 -*-
"""离线测试：不需要启动 ComfyUI。

    python tests/test_studio.py
"""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import studio_spec as S           # noqa: E402
import builder                    # noqa: E402
from paint_data import QUALITY_NEGATIVE, GUARD_NEGATIVE  # noqa: E402

NODE_MODULE = os.path.join(ROOT, "__init__.py")


def run(**kwargs):
    values = S.defaults()
    values.update(kwargs)
    return builder.generate(values)


class SchemaTest(unittest.TestCase):
    def test_fields_unique_and_covered_by_layout(self):
        seen = []
        for section in S.SECTIONS:
            for row in section["rows"]:
                for name, span in row:
                    self.assertTrue(name in S.FIELDS or name in S.FRONTEND_FIELDS,
                                    "%s 既不在 FIELDS 也不在 FRONTEND_FIELDS 里" % name)
                    self.assertIn(span, (1, 2, 3, 4))
                    seen.append(name)
        self.assertEqual(len(seen), len(set(seen)), "面板里有重复字段")
        expected = set(S.FIELDS) | set(S.FRONTEND_FIELDS)
        self.assertEqual(set(seen), expected, "有字段没进面板或有面板字段没定义")

    def test_input_types_match_spec(self):
        schema = S.widget_schema()
        self.assertEqual(list(schema.keys()), list(S.FIELDS.keys()))
        for name, spec in S.FIELDS.items():
            if spec["type"] == "combo":
                self.assertEqual(schema[name][0], list(spec["options"]))
                self.assertIn(S.defaults()[name], spec["options"], "%s 默认值不在选项里" % name)
            elif spec["type"] == "int":
                self.assertEqual(schema[name][0], "INT")

    def test_all_regions_have_fields(self):
        for region in S.REGION_NAMES:
            self.assertIn("彩绘种类-%s" % region, S.FIELDS)

    def test_style_catalog_size(self):
        self.assertEqual(len(S.STYLE_ORDER), 55)
        self.assertEqual(len(S.STYLE_LABELS), len(set(S.STYLE_LABELS)))

    def test_web_spec_matches_python(self):
        spec = S.web_spec()
        self.assertEqual(list(spec["fields"].keys()), list(S.FIELDS.keys()))
        self.assertEqual(spec["sections"], S.SECTIONS)
        self.assertEqual(spec["initial"], S.INITIAL_OVERRIDES)
        self.assertEqual(spec["randomRegions"], S.RANDOM_REGIONS)

    def test_node_module_defines_node(self):
        with open(NODE_MODULE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("BodyPaintStudio", text)
        self.assertIn("WEB_DIRECTORY", text)


class BuilderTest(unittest.TestCase):
    def test_defaults_produce_prompt(self):
        positive, paint, negative, info = run()
        self.assertTrue(positive)
        self.assertIn("body painting", positive)
        self.assertIn("body painting", paint)
        self.assertIn("plastic-looking paint", negative)
        self.assertIn(GUARD_NEGATIVE.split(",")[0], negative)
        self.assertEqual(json.loads(info)["生成模式"], "自动随机部位")

    def test_auto_mode_parts_count(self):
        positive, paint, negative, info = run(生成模式="自动随机部位", seed=7, 随机部位数=5)
        data = json.loads(info)
        self.assertEqual(len(data["部位"]), 5)

    def test_manual_mode_only_selected(self):
        values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
        values["生成模式"] = "逐部位手选"
        values["彩绘种类-右大腿"] = S.STYLE_LABELS[20]
        positive, paint, negative, info = run(**values)
        data = json.loads(info)["部位"]
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["部位"], "右大腿")
        self.assertIn("the right thigh", positive)

    def test_random_motif_resolves_into_known_style(self):
        values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
        values["生成模式"] = "逐部位手选"
        values["彩绘种类-面部"] = "随机图案"
        for seed in range(6):
            _, _, _, info = run(seed=seed, **values)
            record = json.loads(info)["部位"][0]
            self.assertIn(record["风格"], S.STYLE_LABELS)

    def test_auto_mode_never_picks_face(self):
        for seed in range(200):
            for count in (1, 5, len(S.RANDOM_REGIONS)):
                _, _, _, info = run(生成模式="自动随机部位", seed=seed, 随机部位数=count)
                regions = [item["部位"] for item in json.loads(info)["部位"]]
                self.assertNotIn("面部", regions, "seed=%s count=%s 随机到了面部" % (seed, count))
                self.assertLessEqual(len(regions), len(S.RANDOM_REGIONS))

    def test_face_still_selectable_manually(self):
        values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
        values["生成模式"] = "逐部位手选"
        values["彩绘种类-面部"] = "京剧脸谱"
        positive, paint, negative, info = run(**values)
        self.assertIn("the face", positive)
        self.assertIn("peking opera face painting", positive.lower())
        self.assertEqual(json.loads(info)["部位"][0]["部位"], "面部")

    def test_random_part_count_max_matches_pool(self):
        self.assertEqual(len(S.RANDOM_REGIONS), len(S.REGION_NAMES) - 1)
        self.assertNotIn("面部", S.RANDOM_REGIONS)
        self.assertEqual(S.FIELDS["随机部位数"]["max"], len(S.RANDOM_REGIONS))

    def test_body_type_shapes_subject(self):
        positive, _, _, info = run(身材="苗条修长")
        self.assertIn("adult woman with a slender, tall figure", positive)
        self.assertIn("苗条修长", json.loads(info)["人物"])

    def test_body_type_unspecified_is_silent(self):
        positive, _, _, _ = run(身材="不指定")
        self.assertNotIn("with a ", positive.split(". ")[0])

    def test_body_type_without_person(self):
        positive, _, _, _ = run(人物="不指定", 人种="不指定", 身材="骨感模特身材")
        self.assertIn("body painting photography of a figure with a lean, model-thin frame", positive)

    def test_all_body_types_build(self):
        for label, phrase in S.BODY_TYPES.items():
            positive, _, _, _ = run(身材=label)
            if phrase:
                self.assertIn(phrase, positive, label)

    def test_skin_tone_shapes_subject(self):
        positive, _, _, info = run(肤色="小麦肤色")
        self.assertIn("adult woman with wheat-toned tan skin", positive)
        self.assertIn("小麦肤色", json.loads(info)["人物"])

    def test_body_and_skin_joined_once(self):
        positive, _, _, _ = run(身材="苗条修长", 肤色="冷白肤色")
        head = positive.split(". ")[0]
        self.assertEqual(head.count(" with "), 1)
        self.assertIn("a slender, tall figure and cool-toned porcelain-fair skin", head)

    def test_skin_unspecified_is_silent(self):
        positive, _, _, _ = run(身材="不指定", 肤色="不指定")
        self.assertNotIn(" with ", positive.split(". ")[0])

    def test_skin_without_person(self):
        positive, _, _, _ = run(人物="不指定", 人种="不指定", 身材="不指定", 肤色="深棕肤色")
        self.assertIn("body painting photography of a figure with deep brown skin", positive)

    def test_wardrobe_panties_options(self):
        options = S.FIELDS["内裤"]["options"]
        self.assertEqual(options[:2], ["无", "随机"])
        for label, phrase in S.PANTS.items():
            self.assertIn(label, options)
            positive, _, _, info = run(内裤=label)
            self.assertIn(phrase, positive, label)
            self.assertIn(label, json.loads(info)["装扮"])

    def test_panties_none_is_silent(self):
        positive, _, _, info = run(内裤="无", 服饰="日常·基础款")
        for phrase in S.PANTS.values():
            self.assertNotIn(phrase, positive)
        self.assertIn("内裤 无", json.loads(info)["装扮"])

    def test_panties_random_resolves(self):
        seen = set()
        for seed in range(40):
            positive, _, _, info = run(内裤="随机", seed=seed)
            picked = json.loads(info)["装扮"].split(" / ")[2].replace("内裤 ", "")
            self.assertIn(picked, S.PANTS, "随机内裤应落在已定义款式里")
            self.assertIn(S.PANTS[picked], positive)
            seen.add(picked)
        self.assertEqual(len(seen), len(S.PANTS))

    def test_bra_options(self):
        options = S.FIELDS["胸罩"]["options"]
        self.assertEqual(options[:2], ["无", "随机"])
        self.assertEqual(len(options) - 2, len(S.BRAS))
        for label, phrase in S.BRAS.items():
            self.assertIn(label, options)
            positive, _, _, info = run(胸罩=label)
            self.assertIn(phrase, positive, label)
            self.assertIn(label, json.loads(info)["装扮"])

    def test_bra_none_is_silent(self):
        positive, _, _, info = run(胸罩="无", 服饰="日常·基础款")
        for phrase in S.BRAS.values():
            self.assertNotIn(phrase, positive)
        self.assertIn("胸罩 无", json.loads(info)["装扮"])

    def test_bra_random_resolves(self):
        seen = set()
        for seed in range(400):
            positive, _, _, info = run(胸罩="随机", seed=seed)
            picked = json.loads(info)["装扮"].split(" / ")[1].replace("胸罩 ", "")
            self.assertIn(picked, S.BRAS, "随机胸罩应落在已定义款式里")
            seen.add(picked)
        self.assertEqual(len(seen), len(S.BRAS), "随机应覆盖全部 %d 款" % len(S.BRAS))

    def test_bra_catalog_matches_doc(self):
        # 文档 1–20 项全部收录；第 21 项「上空文胸」故意不收
        self.assertEqual(len(S.BRAS), 20)
        self.assertNotIn("上空文胸", " ".join(S.BRAS))
        self.assertIn("塑形·低胸罩杯", S.BRAS)
        self.assertIn("面料·网状薄织", S.BRAS)

    def test_wardrobe_has_no_leftover_panties(self):
        for label in S.WARDROBE:
            self.assertNotIn("内裤", label)

    def test_wardrobe_options_unique(self):
        self.assertEqual(len(S.WARDROBE), len(set(S.WARDROBE)))
        self.assertEqual(len(S.WARDROBE), len(S.FIELDS["服饰"]["options"]) - 1)
        self.assertEqual(len(S.PANTS), len(set(S.PANTS)))
        self.assertEqual(len(S.PANTS), len(S.FIELDS["内裤"]["options"]) - 2)

    def test_body_random_resolves(self):
        seen = set()
        for seed in range(80):
            positive, _, _, info = run(身材="随机", seed=seed)
            body = json.loads(info)["人物"].split(" / ")[3]
            self.assertNotEqual(body, "不指定")
            self.assertIn(body, S.BODY_TYPES)
            self.assertIn(S.BODY_TYPES[body], positive)
            seen.add(body)
        self.assertEqual(len(seen), len(S.BODY_TYPES) - 1, "随机身材应覆盖全部 8 种")

    def test_body_default_is_unspecified(self):
        self.assertEqual(S.FIELDS["身材"]["options"][0], "不指定")
        self.assertEqual(S.defaults()["身材"], "不指定")

    def test_skin_random_resolves(self):
        seen = set()
        for seed in range(60):
            positive, _, _, info = run(肤色="随机", seed=seed)
            tone = json.loads(info)["人物"].split(" / ")[4]
            self.assertNotEqual(tone, "不指定")
            self.assertIn(tone, S.SKIN_TONES)
            self.assertIn(S.SKIN_TONES[tone], positive)
            seen.add(tone)
        self.assertGreater(len(seen), 3, "随机肤色应覆盖多种取值")

    def test_skin_default_is_unspecified(self):
        self.assertEqual(S.FIELDS["肤色"]["options"][0], "不指定")
        self.assertEqual(S.defaults()["肤色"], "不指定")

    def test_all_skin_tones_build(self):
        for label, phrase in S.SKIN_TONES.items():
            positive, _, _, _ = run(肤色=label)
            if phrase:
                self.assertIn(phrase, positive, label)

    def test_props_options(self):
        options = S.FIELDS["道具"]["options"]
        self.assertIn("铃铛", options)
        self.assertNotIn("斗笠", options)
        self.assertEqual(len(options) - 1, len(S.PROPS))
        positive, _, _, info = run(道具="铃铛")
        self.assertIn("holding a small bell", positive)
        self.assertIn("铃铛", json.loads(info)["道具"])
        for label in ("剑", "铃铛", "长鞭"):
            out, _, _, _ = run(道具=label)
            self.assertIn(S.PROPS[label], out, label)
    # --- 体式四分类（瑜伽 / 健身 / 体操 / 一字马） -------------------------
    def test_lib_ctrl_options(self):
        expect = {
            "瑜伽姿势": 40,
            "健身姿势": 35,
            "体操姿势": 30,
            "一字马姿势": 16,
        }
        self.assertEqual([c for _, (_, c) in S.LIB_GROUPS.items()], list(expect))
        for ctrl, count in expect.items():
            options = S.FIELDS[ctrl]["options"]
            self.assertEqual(options[:3], ["随机", "不指定", "无"])
            self.assertEqual(len(options), count + 3, ctrl)

    def test_lib_tables_no_prefix(self):
        # 分表里的键都不带「分类·」前缀了，也不再有一个总下拉
        self.assertNotIn("人物姿势", S.FIELDS)
        for cat, (table, ctrl) in S.LIB_GROUPS.items():
            for name in table:
                self.assertNotIn("\u00b7", name, "%s 里仍有前缀: %s" % (ctrl, name))
        self.assertEqual(len(S.LIB_POSES), 121)

    def test_lib_all_options_build(self):
        for cat, (table, ctrl) in S.LIB_GROUPS.items():
            for name, text in table.items():
                positive, _, _, info = run(**{ctrl: name})
                self.assertIn(text, positive, "%s / %s" % (ctrl, name))
                self.assertIn("%s:%s" % (ctrl, name), json.loads(info)["体式"])

    def test_lib_none_is_silent(self):
        for cat, (table, ctrl) in S.LIB_GROUPS.items():
            for label in ("\u4e0d\u6307\u5b9a", "\u65e0"):
                positive, _, _, info = run(**{ctrl: label})
                for text in table.values():
                    self.assertNotIn(text, positive)
                self.assertEqual(json.loads(info)["体式"], "不指定")

    def test_lib_random_within_category(self):
        for cat, (table, ctrl) in S.LIB_GROUPS.items():
            seen = set()
            for seed in range(120):
                positive, _, _, info = run(**{ctrl: "\u968f\u673a", "seed": seed})
                picked = json.loads(info)["体式"].split(":", 1)[1]
                self.assertIn(picked, table, "%s 抽到了不属于该类的 %s" % (ctrl, picked))
                self.assertIn(table[picked], positive)
                seen.add(picked)
            self.assertGreater(len(seen), 3, ctrl)

    def test_lib_no_explicit_content(self):
        banned = ("moan", "moaning", "pheromone", "penis", "vagina", "intercourse",
                  "nude", "naked", "aroused", "orgasm")
        for cat, (table, ctrl) in S.LIB_GROUPS.items():
            for name, text in table.items():
                low = " " + text.lower() + " "
                for word in banned:
                    self.assertNotIn(word, low, "%s/%s 含 %s" % (ctrl, name, word))

    def test_lib_combines_with_base_pose(self):
        positive, _, _, _ = run(姿势="\u4e0d\u6307\u5b9a", 瑜伽姿势="\u6811\u5f0f")
        self.assertIn(S.YOGA_POSES["\u6811\u5f0f"], positive)

    def test_lib_two_categories_warn(self):
        _, _, _, info = run(瑜伽姿势="\u6811\u5f0f", 体操姿势="\u5012\u7acb")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("互相打架" in t for t in tips), tips)

    # --- 人物形态与年龄 ----------------------------------------------------
    def test_people_options_exact(self):
        self.assertEqual(list(S.PEOPLE), [
            "成年女性", "成年男性", "男人", "1个男人和1个女人", "1个男人", "1个女人", "不指定",
        ])
        self.assertEqual(list(S.AGE_RANGES), ["不指定", "18-20", "20-30", "30-40", "40-50"])

    def test_people_build(self):
        cases = {
            "成年女性": ("a", "adult woman"),
            "成年男性": ("a", "adult man"),
            "男人": ("a man", None),
            "1个男人和1个女人": ("a man and a woman", None),
            "1个男人": ("one man", None),
            "1个女人": ("one woman", None),
        }
        for label, (head, tail) in cases.items():
            positive, _, _, _ = run(人物=label)
            self.assertIn("body painting photography of " + head, positive, label)
            if tail:
                self.assertIn(tail, positive.split(". ")[0], label)

        # 单数/双人不再套「人种 + 身材/肤色」那一套
        positive, _, _, info = run(人物="男人", 身材="苗条修长", 肤色="小麦肤色")
        self.assertTrue(positive.startswith("body painting photography of a man,"))
        self.assertNotIn("slender", positive)
        self.assertNotIn("tan skin", positive)
        self.assertTrue(any("只写了单个人" in t for t in json.loads(info)["提示"]))

    def test_age_range_in_lead(self):
        for label, text in S.AGE_RANGES.items():
            positive, _, _, info = run(年龄=label)
            if text:
                self.assertIn(text, positive, label)
            self.assertIn("年龄 " + label, json.loads(info)["人物"])

    def test_age_sits_between_person_and_view(self):
        positive, _, _, _ = run(人物="成年女性", 年龄="30-40", 视角="正面", 角度="不指定")
        head = positive.split(". ")[0]
        self.assertLess(head.index("adult woman"), head.index("aged 30 to 40"))
        self.assertLess(head.index("aged 30 to 40"), head.index("front view"))

    def test_age_18_20_warns_with_adult_label(self):
        _, _, _, info = run(人物="成年女性", 年龄="18-20")
        self.assertTrue(any("往更小画" in t for t in json.loads(info)["提示"]))
        _, _, _, info = run(人物="1个女人", 年龄="18-20")
        self.assertFalse(any("往更小画" in t for t in json.loads(info)["提示"]))

    # --- 摄影风格 ----------------------------------------------------------
    def test_photo_style_options(self):
        options = S.FIELDS["摄影风格"]["options"]
        self.assertEqual(options[:3], ["随机", "不指定", "无"])
        self.assertEqual(len(options), len(S.PHOTO_STYLES) + 3)
        self.assertEqual(len(S.PHOTO_STYLES), 24)   # 25 种里高调/低调合并为一项
        self.assertIn("高调 / 低调", S.PHOTO_STYLES)
        for label in S.PHOTO_STYLES:
            self.assertIn(label, options)

    def test_photo_style_off_by_default(self):
        # 「随机」是首项，所以默认取到的是一个真实风格；「不指定 / 无」才不出词
        self.assertEqual(S.FIELDS["摄影风格"]["options"][0], "随机")
        for label in ("不指定", "无"):
            positive, _, _, info = run(摄影风格=label)
            for text in S.PHOTO_STYLES.values():
                self.assertNotIn(text, positive)
            self.assertEqual(json.loads(info)["摄影风格"], label)

    def test_photo_style_all_build(self):
        for label, text in S.PHOTO_STYLES.items():
            positive, _, _, info = run(摄影风格=label)
            self.assertIn(text[0].upper() + text[1:] + ".", positive, label)
            self.assertEqual(json.loads(info)["摄影风格"], label)

    def test_photo_style_none_is_silent(self):
        for label in ("不指定", "无"):
            positive, _, _, info = run(摄影风格=label)
            for text in S.PHOTO_STYLES.values():
                self.assertNotIn(text, positive)
            self.assertEqual(json.loads(info)["摄影风格"], label)

    def test_photo_style_random_resolves(self):
        seen = set()
        for seed in range(160):
            positive, _, _, info = run(摄影风格="随机", seed=seed)
            picked = json.loads(info)["摄影风格"]
            self.assertIn(picked, S.PHOTO_STYLES)
            text = S.PHOTO_STYLES[picked]
            self.assertIn(text[0].upper() + text[1:] + ".", positive)
            seen.add(picked)
        self.assertEqual(len(seen), len(S.PHOTO_STYLE_POOL))

    def test_photo_style_sits_after_lead_before_paint(self):
        positive, _, _, _ = run(摄影风格="黑白摄影")
        self.assertLess(positive.index("body painting photography of"),
                        positive.index("Black and white photography,"))
        self.assertLess(positive.index("Black and white photography,"),
                        positive.index("detailed body painting"))

    def test_photo_style_has_no_subject_words(self):
        # 原文里的主题词不该混进来：这里画的是人，不是香水瓶/汉堡/戒指
        banned = ("perfume", "burger", "diamond ring", "bottle", "watch", "the dish",
                  "traveller", "baker", "cologne")
        for label, text in S.PHOTO_STYLES.items():
            low = " " + text.lower() + " "
            for word in banned:
                self.assertNotIn(word, low, "%s 含主题词 %s" % (label, word))

    def test_lighting_options(self):
        options = S.FIELDS["打光"]["options"]
        self.assertEqual(options[:3], ["随机", "不指定", "无"])
        self.assertEqual(len(options), len(S.LIGHTING_BY_ZH) + 3)
        for label in ("不指定", "无"):
            positive, _, _, info = run(打光=label)
            for _, text in S.LIGHTING_BY_ZH.values():
                if text:
                    self.assertNotIn(text, positive)
            self.assertEqual(json.loads(info)["打光"], label)
        for label, (_, text) in S.LIGHTING_BY_ZH.items():
            if not text:
                continue
            out, _, _, _ = run(打光=label)
            self.assertIn(text, out, label)

    def test_lighting_random_skips_control_items(self):
        seen = set()
        for seed in range(60):
            _, _, _, info = run(打光="随机", seed=seed)
            picked = json.loads(info)["打光"]
            self.assertIn(picked, S.LIGHTING_BY_ZH, "随机打光应落在真实布光里")
            seen.add(picked)
        self.assertEqual(len(seen), len(S.LIGHTING_BY_ZH))

    def test_ethnicity_options(self):
        options = S.FIELDS["人种"]["options"]
        self.assertEqual(options[0], "随机")
        self.assertIn("中国人", options)
        self.assertEqual(len(options), len(S.ETHNICITY) + 1)
        positive, _, _, info = run(人种="中国人")
        self.assertIn("Chinese", positive)
        self.assertEqual(json.loads(info)["人物"].split(" / ")[1], "中国人")
        # 随机不会抽到「不指定」
        for seed in range(60):
            _, _, _, info = run(人种="随机", seed=seed)
            self.assertNotEqual(json.loads(info)["人物"].split(" / ")[1], "不指定")

    def test_output_type_photo_has_no_paint_tags(self):
        # 写真模式：即使选了部位/覆盖形式，正向也必须完全没有彩绘标签
        banned = ("body paint", "painted", "paint", "tattoo", "face paint", "body art")
        base = {
            "生成模式": "逐部位手选",
            "彩绘种类-背部": "中国水墨",
            "彩绘种类-胸部": "部落图腾",
            "覆盖形式": "全身",
            "配色": "高饱和霓虹",
            "技法": "喷枪渐变",
            "发光效果": "开启",
            "出图类型": "写真",
            "画质词": "开启",
        }
        positive, paint, negative, info = run(**base)
        low = positive.lower()
        for word in banned:
            self.assertNotIn(word, low, "写真正向出现了 %s" % word)
        self.assertEqual(paint, "")
        self.assertIn("portrait photography of", positive)
        self.assertIn("natural skin texture", positive)
        self.assertNotIn("painted skin texture", positive)
        # 负向里反过来要压制彩绘
        self.assertIn("body paint", negative)
        data = json.loads(info)
        self.assertEqual(data["出图类型"], "写真")
        self.assertEqual(data["部位"], [])
        self.assertEqual(data["彩绘标签"], "")
        self.assertTrue(any("写真" in t for t in data["提示"]))

    def test_output_type_paint_default_unchanged(self):
        positive, paint, negative, info = run(**{
            "出图类型": "彩绘",
            "生成模式": "逐部位手选",
            "彩绘种类-背部": "中国水墨",
        })
        self.assertIn("body painting photography of", positive)
        self.assertIn("body painting", paint)
        self.assertEqual(json.loads(info)["出图类型"], "彩绘")

    def test_output_type_photo_with_defaults(self):
        # 默认（自动随机部位）切到写真，同样不能漏出彩绘词
        positive, paint, _, _ = run(出图类型="写真")
        low = positive.lower()
        for word in ("body paint", "painted", "tattoo"):
            self.assertNotIn(word, low)
        self.assertEqual(paint, "")

    def test_generation_mode_control_items(self):
        self.assertEqual(S.FIELDS["生成模式"]["options"],
                         ["自动随机部位", "逐部位手选", "无", "不指定"])
        self.assertEqual(S.defaults()["生成模式"], "自动随机部位")
        for mode in ("无", "不指定"):
            # 即使手选了部位，也应被整体忽略
            values = {
                "生成模式": mode,
                "彩绘种类-背部": "中国水墨",
                "覆盖形式": "全身",
            }
            positive, paint, _, info = run(**values)
            data = json.loads(info)
            self.assertEqual(paint, "", mode)
            self.assertEqual(data["部位"], [], mode)
            self.assertNotIn("detailed body painting", positive, mode)
            self.assertTrue(any("不生成任何彩绘部位" in t for t in data["提示"]), mode)

    def test_scene_batch1_options(self):
        core = S.FIELDS["核心场景"]["options"]
        inner = S.FIELDS["室内细分"]["options"]
        self.assertEqual(core[:2], ["随机", "不指定"])
        self.assertEqual(inner[:2], ["随机", "不指定"])
        self.assertEqual(len(core), 35 + 2)
        self.assertEqual(len(inner), 66 + 2)
        self.assertEqual(S.defaults()["核心场景"], "不指定")
        self.assertEqual(S.defaults()["室内细分"], "不指定")

    def test_scene_batch1_build(self):
        for label, text in S.SCENE_CORE.items():
            positive, _, _, info = run(核心场景=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["核心场景"], label)
        for label, text in S.SCENE_INDOOR.items():
            positive, _, _, info = run(室内细分=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["室内细分"], label)

    def test_scene_batch1_none_is_silent(self):
        positive, _, _, _ = run()
        for text in list(S.SCENE_CORE.values()) + list(S.SCENE_INDOOR.values()):
            self.assertNotIn(text, positive)

    def test_scene_batch1_random_pools(self):
        for ctrl, table, pool in (
            ("核心场景", S.SCENE_CORE, S.SCENE_CORE_POOL),
            ("室内细分", S.SCENE_INDOOR, S.SCENE_INDOOR_POOL),
        ):
            seen = set()
            for seed in range(200):
                positive, _, _, info = run(**{ctrl: "随机", "seed": seed})
                picked = json.loads(info)[ctrl]
                self.assertIn(picked, table)
                self.assertIn(table[picked], positive)
                seen.add(picked)
            self.assertGreater(len(seen), 10, ctrl)

    def test_scene_batch1_no_category_prefix_in_prompt(self):
        for ctrl, table in (("核心场景", S.SCENE_CORE), ("室内细分", S.SCENE_INDOOR)):
            for label, text in table.items():
                self.assertNotIn("·", text, "%s 的提示词里带了分类符" % label)

    def test_scene_batch1_conflict_warns(self):
        _, _, _, info = run(核心场景="湖边", 室内细分="居住·采光客厅")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("室内细分" in t and "打架" in t for t in tips), tips)

    def test_outdoor_batch_options(self):
        opts = S.FIELDS["室外细分"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(opts), 144 + 2)
        self.assertEqual(len(S.SCENE_OUTDOOR), 144)
        self.assertEqual(sum(1 for k in S.SCENE_OUTDOOR if k.startswith("半室外·")), 28)
        self.assertEqual(sum(1 for k in S.SCENE_OUTDOOR if k.startswith("室外·")), 116)
        self.assertEqual(S.defaults()["室外细分"], "不指定")

    def test_outdoor_batch_build(self):
        for label, text in S.SCENE_OUTDOOR.items():
            positive, _, _, info = run(室外细分=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["室外细分"], label)

    def test_outdoor_batch_none_is_silent(self):
        positive, _, _, _ = run()
        for text in S.SCENE_OUTDOOR.values():
            self.assertNotIn(text, positive)

    def test_outdoor_batch_random_pool(self):
        seen = set()
        for seed in range(400):
            positive, _, _, info = run(室外细分="随机", seed=seed)
            picked = json.loads(info)["室外细分"]
            self.assertIn(picked, S.SCENE_OUTDOOR)
            self.assertIn(S.SCENE_OUTDOOR[picked], positive)
            seen.add(picked)
        self.assertGreater(len(seen), 60)

    def test_outdoor_batch_no_category_prefix_in_prompt(self):
        for label, text in S.SCENE_OUTDOOR.items():
            self.assertNotIn("·", text, "%s 的提示词里带了分类符" % label)

    def test_outdoor_batch_conflict_warns(self):
        _, _, _, info = run(室外细分="室外·沙滩", 室内细分="居住·采光客厅")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("室外细分" in t and "打架" in t for t in tips), tips)

    # --- 情趣场景（第三批 · 40 档） ---------------------------------------
    def test_erotic_scene_options(self):
        opts = S.FIELDS["情趣场景"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(opts), 40 + 2)
        self.assertEqual(len(S.SCENE_EROTIC), 40)
        self.assertEqual(len(set(S.SCENE_EROTIC)), 40)
        self.assertEqual(S.defaults()["情趣场景"], "不指定")

    def test_erotic_scene_in_nsfw_section(self):
        nsfw = [s for s in S.SECTIONS if s["id"] == "nsfw"][0]
        names = [c[0] for row in nsfw["rows"] for c in row]
        self.assertIn("情趣场景", names)

    def test_erotic_scene_build(self):
        for label, text in S.SCENE_EROTIC.items():
            positive, _, _, info = run(情趣场景=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["情趣场景"], label)
            self.assertNotIn("·", text, "%s 的提示词里带了分类符" % label)

    def test_erotic_scene_none_is_silent(self):
        for ctrl in ("不指定",):
            positive, _, _, info = run(情趣场景=ctrl)
            for text in S.SCENE_EROTIC.values():
                self.assertNotIn(text, positive)
            self.assertEqual(json.loads(info)["情趣场景"], "不指定")

    def test_erotic_scene_random_pool(self):
        seen = set()
        for seed in range(200):
            positive, _, _, info = run(情趣场景="随机", seed=seed)
            picked = json.loads(info)["情趣场景"]
            self.assertIn(picked, S.SCENE_EROTIC)
            self.assertIn(S.SCENE_EROTIC[picked], positive)
            seen.add(picked)
        self.assertGreater(len(seen), 20)

    def test_erotic_scene_conflict_warns(self):
        _, _, _, info = run(情趣场景="丝绒床榻", 核心场景="湖边")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("情趣场景" in t and "打架" in t for t in tips), tips)

    def test_erotic_scene_overrides_indoor_outdoor_default(self):
        # 「室内场景」默认是「随机」，选情趣场景后必须让位，否则一句里两个地点
        positive, _, _, info = run(情趣场景="丝绒床榻", seed=1)
        self.assertIn(S.SCENE_EROTIC["丝绒床榻"], positive)
        for phrase in S.INDOOR.values():
            if phrase:
                self.assertNotIn(phrase, positive)
        tips = json.loads(info)["提示"]
        self.assertTrue(any("情趣场景" in t and "优先" in t for t in tips), tips)
        self.assertFalse(any("场景" in t and "打架" in t for t in tips), tips)

    def test_erotic_scene_guard_toggle_warns(self):
        _, _, _, info = run(情趣场景="丝绒床榻", 艺术向保护="开启")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("情趣场景" in t and "艺术向保护" in t for t in tips), tips)
        _, _, _, info = run(情趣场景="丝绒床榻", 艺术向保护="关闭")
        tips = json.loads(info)["提示"]
        self.assertFalse(any("艺术向保护" in t for t in tips), tips)

    # --- 融合姿势（第五份清单 · 33 体式 × 3 插入方式 = 99 档） ---------------
    def test_fusion_options(self):
        opts = S.FIELDS["融合姿势"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(S.FUSION_POSES), 99)
        self.assertEqual(len(opts), 99 + 2)
        self.assertEqual(len(opts), len(set(opts)))
        self.assertEqual(S.defaults()["融合姿势"], "不指定")

    def test_fusion_poses_come_from_lib_tables(self):
        lib = {}
        for cat, (table, _) in S.LIB_GROUPS.items():
            for name, en in table.items():
                lib[name] = en
        self.assertEqual(len(S.FUSION_POSE_NAMES), 33)
        self.assertEqual(len(set(S.FUSION_POSE_NAMES)), 33)
        for name in S.FUSION_POSE_NAMES:
            self.assertIn(name, lib, "%s 不在四张体式表里" % name)
            for act in S.FUSION_ACTS:
                label = "%s·%s" % (name, act)
                self.assertIn(label, S.FUSION_POSES)
                self.assertTrue(S.FUSION_POSES[label].startswith(lib[name]), label)
                self.assertIn(S.FUSION_ACTS[act], S.FUSION_POSES[label], label)

    def test_fusion_in_action_section(self):
        nsfw = [s for s in S.SECTIONS if s["id"] == "nsfw"][0]
        names = [c[0] for row in nsfw["rows"] for c in row]
        self.assertIn("融合姿势", names)

    def test_fusion_build(self):
        for label, text in S.FUSION_POSES.items():
            positive, _, _, info = run(融合姿势=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["融合姿势"], label)

    def test_fusion_none_is_silent(self):
        positive, _, _, info = run(融合姿势="不指定")
        for text in S.FUSION_POSES.values():
            self.assertNotIn(text, positive)
        self.assertEqual(json.loads(info)["融合姿势"], "不指定")

    def test_fusion_random_pool(self):
        seen = set()
        for seed in range(400):
            positive, _, _, info = run(融合姿势="随机", seed=seed)
            picked = json.loads(info)["融合姿势"]
            self.assertIn(picked, S.FUSION_POSES)
            self.assertIn(S.FUSION_POSES[picked], positive)
            seen.add(picked)
        self.assertGreater(len(seen), 60)

    def test_fusion_warns_on_guard_and_stacking(self):
        _, _, _, info = run(融合姿势="竖叉右前·阴道", 艺术向保护="开启", 瑜伽姿势="鱼式")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("融合姿势" in t and "艺术向保护" in t for t in tips), tips)
        self.assertTrue(any("融合姿势" in t and "拉扯" in t for t in tips), tips)
        self.assertTrue(any("融合姿势" in t and "1个男人和1个女人" in t for t in tips), tips)
        _, _, _, info = run(融合姿势="竖叉右前·阴道", 艺术向保护="关闭", 人物="1个男人和1个女人")
        tips = json.loads(info)["提示"]
        self.assertFalse(any("融合姿势" in t for t in tips), tips)

    # --- 自慰姿势（《自慰姿势》300 行 · 12 工具 × 5 附加 = 60 档） -----------
    def test_masturbation_options(self):
        opts = S.FIELDS["自慰姿势"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(S.MASTURBATION_POSES), 60)
        self.assertEqual(len(opts), 60 + 2)
        self.assertEqual(len(opts), len(set(opts)))
        self.assertEqual(S.defaults()["自慰姿势"], "不指定")

    def test_masturbation_grid_shape(self):
        self.assertEqual(len(S.MASTURBATION_TOOLS), 12)
        self.assertEqual(len(S.MASTURBATION_EXTRAS), 5)
        for tool in S.MASTURBATION_TOOLS:
            for way in S.MASTURBATION_EXTRAS:
                label = "%s·%s" % (tool, way)
                self.assertIn(label, S.MASTURBATION_POSES)
                text = S.MASTURBATION_POSES[label]
                self.assertTrue(text.startswith(S.MASTURBATION_TOOLS[tool]), label)
                extras = S.MASTURBATION_HAND_EXTRAS if tool == "手指" else S.MASTURBATION_EXTRAS
                self.assertIn(extras[way], text, label)
                self.assertNotIn("·", text, "%s 的提示词里带了分类符" % label)

    def test_masturbation_in_nsfw_section(self):
        nsfw = [s for s in S.SECTIONS if s["id"] == "nsfw"][0]
        names = [c[0] for row in nsfw["rows"] for c in row]
        self.assertIn("自慰姿势", names)

    def test_masturbation_build(self):
        for label, text in S.MASTURBATION_POSES.items():
            positive, _, _, info = run(自慰姿势=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["自慰姿势"], label)

    def test_masturbation_none_is_silent(self):
        positive, _, _, info = run(自慰姿势="不指定")
        for text in S.MASTURBATION_POSES.values():
            self.assertNotIn(text, positive)
        self.assertEqual(json.loads(info)["自慰姿势"], "不指定")

    def test_masturbation_random_pool(self):
        seen = set()
        for seed in range(300):
            positive, _, _, info = run(自慰姿势="随机", seed=seed)
            picked = json.loads(info)["自慰姿势"]
            self.assertIn(picked, S.MASTURBATION_POSES)
            self.assertIn(S.MASTURBATION_POSES[picked], positive)
            seen.add(picked)
        self.assertGreater(len(seen), 40)

    def test_masturbation_warns(self):
        _, _, _, info = run(自慰姿势="手指·阴蒂", 艺术向保护="开启", 融合姿势="竖叉右前·阴道",
                            人物="1个男人和1个女人")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("自慰姿势" in t and "艺术向保护" in t for t in tips), tips)
        self.assertTrue(any("自慰姿势" in t and "融合姿势" in t for t in tips), tips)
        self.assertTrue(any("自慰姿势" in t and "成年女性" in t for t in tips), tips)
        _, _, _, info = run(自慰姿势="手指·阴蒂", 艺术向保护="关闭", 人物="成年女性")
        tips = json.loads(info)["提示"]
        self.assertFalse(any("自慰姿势" in t for t in tips), tips)

    # --- 男女性爱姿势（《男女性爱姿势》300 行 · 15 姿势 × 4 插入 = 60 档） ---
    def test_sex_options(self):
        opts = S.FIELDS["男女性爱姿势"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(S.SEX_POSES), 60)
        self.assertEqual(len(opts), 60 + 2)
        self.assertEqual(len(opts), len(set(opts)))
        self.assertEqual(S.defaults()["男女性爱姿势"], "不指定")

    def test_sex_grid_shape(self):
        self.assertEqual(len(S.SEX_POSITIONS), 15)
        self.assertEqual(len(S.SEX_ACTS), 4)
        for pos in S.SEX_POSITIONS:
            for act in S.SEX_ACTS:
                label = "%s·%s" % (pos, act)
                self.assertIn(label, S.SEX_POSES)
                text = S.SEX_POSES[label]
                self.assertTrue(text.startswith(S.SEX_POSITIONS[pos]), label)
                self.assertIn(S.SEX_ACTS[act], text, label)
                self.assertNotIn("·", text, "%s 的提示词里带了分类符" % label)

    def test_sex_in_action_section(self):
        nsfw = [s for s in S.SECTIONS if s["id"] == "nsfw"][0]
        names = [c[0] for row in nsfw["rows"] for c in row]
        self.assertIn("男女性爱姿势", names)

    def test_sex_build(self):
        for label, text in S.SEX_POSES.items():
            positive, _, _, info = run(男女性爱姿势=label)
            self.assertIn(text, positive, label)
            self.assertEqual(json.loads(info)["男女性爱姿势"], label)

    def test_sex_none_is_silent(self):
        positive, _, _, info = run(男女性爱姿势="不指定")
        for text in S.SEX_POSES.values():
            self.assertNotIn(text, positive)
        self.assertEqual(json.loads(info)["男女性爱姿势"], "不指定")

    def test_sex_random_pool(self):
        seen = set()
        for seed in range(300):
            positive, _, _, info = run(男女性爱姿势="随机", seed=seed)
            picked = json.loads(info)["男女性爱姿势"]
            self.assertIn(picked, S.SEX_POSES)
            self.assertIn(S.SEX_POSES[picked], positive)
            seen.add(picked)
        self.assertGreater(len(seen), 40)

    def test_sex_warns(self):
        _, _, _, info = run(男女性爱姿势="女上位·抽插", 艺术向保护="开启", 自慰姿势="手指·阴蒂")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("男女性爱姿势" in t and "艺术向保护" in t for t in tips), tips)
        self.assertTrue(any("男女性爱姿势" in t and "自慰姿势" in t for t in tips), tips)
        self.assertTrue(any("男女性爱姿势" in t and "1个男人和1个女人" in t for t in tips), tips)
        _, _, _, info = run(男女性爱姿势="女上位·抽插", 艺术向保护="关闭", 人物="1个男人和1个女人")
        tips = json.loads(info)["提示"]
        self.assertFalse(any("男女性爱姿势" in t for t in tips), tips)

    def test_sex_overrides_default_base_pose(self):
        positive, _, _, info = run(男女性爱姿势="女上位·抽插", 人物="1个男人和1个女人", 艺术向保护="关闭")
        self.assertNotIn("standing naturally", positive)
        self.assertIn(S.SEX_POSES["女上位·抽插"], positive)
        tips = json.loads(info)["提示"]
        self.assertTrue(any("自然站立" in t for t in tips), tips)
        positive, _, _, info = run(男女性爱姿势="女上位·抽插", 姿势="侧身回望", 人物="1个男人和1个女人",
                                   艺术向保护="关闭")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("侧身回望" in t and "拉扯" in t for t in tips), tips)

    def test_paint_section_four_per_row(self):
        paint = [s for s in S.SECTIONS if s["id"] == "paint"][0]
        self.assertEqual(len(S.REGION_NAMES), 16)
        self.assertEqual(len(paint["rows"]), 4, "16 个部位应排成 4 行（每行 4 个）")
        flat = []
        for row in paint["rows"]:
            self.assertEqual(len(row), 4, row)
            self.assertEqual([span for _, span in row], [1, 1, 1, 1], row)
            flat.extend(name for name, _ in row)
        self.assertEqual(flat, ["彩绘种类-%s" % r for r in S.REGION_NAMES])

    def test_paint_rows_odd_length_pads_last(self):
        rows = S._paint_rows(["面部", "颈部", "肩部"])
        self.assertEqual(rows, [
            [("彩绘种类-面部", 2), ("彩绘种类-颈部", 1), ("彩绘种类-肩部", 1)],
        ])
        self.assertEqual(sum(span for _, span in rows[0]), S.GRID_COLUMNS)

    def test_every_section_uses_four_column_grid(self):
        for section in S.SECTIONS:
            for row in section["rows"]:
                self.assertLessEqual(sum(span for _, span in row), S.GRID_COLUMNS,
                                     "%s 的一行超过 4 列" % section["id"])

    def test_nsfw_section_contents(self):
        ids = [s["id"] for s in S.SECTIONS]
        self.assertIn("nsfw", ids)
        self.assertEqual(ids.index("nsfw"), ids.index("action") + 1)
        self.assertEqual(ids.index("paint"), ids.index("nsfw") + 1)
        nsfw = [s for s in S.SECTIONS if s["id"] == "nsfw"][0]
        names = [c[0] for row in nsfw["rows"] for c in row]
        self.assertEqual(names, ["情趣场景", "融合姿势", "男女性爱姿势", "自慰姿势"])
        self.assertEqual([span for row in nsfw["rows"] for _, span in row], [1, 1, 1, 1])
        self.assertTrue(nsfw.get("collapsed"), "NSFW 组应默认折叠（与其他参数一致）")
        action = [s for s in S.SECTIONS if s["id"] == "action"][0]
        action_names = [c[0] for row in action["rows"] for c in row]
        for name in names:
            self.assertNotIn(name, action_names)

    def test_expression_options(self):
        opts = S.FIELDS["表情"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(S.EXPRESSIONS), 17)
        self.assertEqual(len(opts), 17 + 2)
        self.assertEqual(S.defaults()["表情"], "不指定")

    def test_expression_in_model_section(self):
        model = [s for s in S.SECTIONS if s["id"] == "model"][0]
        names = [c[0] for row in model["rows"] for c in row]
        self.assertIn("表情", names)

    def test_expression_build(self):
        for label, text in S.EXPRESSIONS.items():
            positive, _, _, info = run(表情=label)
            self.assertIn("with " + text, positive, label)
            self.assertEqual(json.loads(info)["表情"], label)

    def test_expression_none_is_silent(self):
        positive, _, _, info = run(表情="不指定")
        for text in S.EXPRESSIONS.values():
            self.assertNotIn(text, positive)
        self.assertEqual(json.loads(info)["表情"], "不指定")

    def test_expression_random_pool(self):
        seen = set()
        for seed in range(200):
            positive, _, _, info = run(表情="随机", seed=seed)
            picked = json.loads(info)["表情"]
            self.assertIn(picked, S.EXPRESSIONS)
            self.assertIn(S.EXPRESSIONS[picked], positive)
            seen.add(picked)
        self.assertEqual(len(seen), len(S.EXPRESSIONS))

    def test_expression_sits_in_lead_sentence(self):
        positive, _, _, _ = run(表情="俏皮眨眼")
        lead = positive.split(". ")[0]
        self.assertIn("with a playful wink", lead)

    def test_mood_options(self):
        opts = S.FIELDS["氛围感觉"]["options"]
        self.assertEqual(opts[:2], ["随机", "不指定"])
        self.assertEqual(len(opts), 80 + 2)
        self.assertEqual(len(S.SCENE_MOOD), 80)
        self.assertEqual(S.defaults()["氛围感觉"], "不指定")
        self.assertEqual(S.FIELDS["氛围感觉"]["label"], "氛围感觉")

    def test_mood_section_is_style(self):
        style = [s for s in S.SECTIONS if s["id"] == "style"][0]
        names = [c[0] for row in style["rows"] for c in row]
        self.assertIn("氛围感觉", names)
        self.assertIn("摄影风格", names)

    def test_mood_build(self):
        for label, text in S.SCENE_MOOD.items():
            positive, _, _, info = run(氛围感觉=label)
            self.assertIn(text[0].upper() + text[1:] + ".", positive, label)
            self.assertEqual(json.loads(info)["氛围感觉"], label)

    def test_mood_none_is_silent(self):
        positive, _, _, _ = run()
        for text in S.SCENE_MOOD.values():
            self.assertNotIn(text[0].upper() + text[1:], positive)

    def test_mood_random_pool(self):
        seen = set()
        for seed in range(300):
            positive, _, _, info = run(氛围感觉="随机", seed=seed)
            picked = json.loads(info)["氛围感觉"]
            self.assertIn(picked, S.SCENE_MOOD)
            cap = S.SCENE_MOOD[picked]
            self.assertIn(cap[0].upper() + cap[1:] + ".", positive)
            seen.add(picked)
        self.assertGreater(len(seen), 40)

    def test_mood_placeable_in_photo_mode(self):
        positive, _, _, info = run(出图类型="写真", 氛围感觉="电影感")
        self.assertIn("Cinematic mood.", positive)
        self.assertEqual(json.loads(info)["氛围感觉"], "电影感")

    def test_seed_reproducible(self):
        a = run(seed=12345)
        b = run(seed=12345)
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[1], b[1])

    def test_full_body_fallback_when_nothing_selected(self):
        values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
        values["生成模式"] = "逐部位手选"
        values["覆盖形式"] = "全身"
        positive, paint, negative, info = run(**values)
        data = json.loads(info)
        self.assertEqual(len(data["部位"]), 1)
        self.assertTrue(any("自动补上" in w for w in data["提示"]))
        self.assertIn("full-body paint", positive)

    def test_empty_selection_warns(self):
        values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
        values["生成模式"] = "逐部位手选"
        positive, paint, negative, info = run(**values)
        self.assertEqual(paint, "")
        self.assertTrue(any("未启用任何部位" in w for w in json.loads(info)["提示"]))
        self.assertIn("body painting photography", positive)

    def test_guard_can_be_disabled(self):
        _, _, negative, _ = run(艺术向保护="关闭")
        self.assertNotIn("explicit nudity", negative)
        self.assertIn("plastic-looking paint", negative)

    def test_indoor_scene_used(self):
        positive, _, _, info = run(场景类型="室内", 室内场景="花店")
        self.assertIn("flower shop", positive)
        self.assertEqual(json.loads(info)["室内场景"], "花店")

    def test_outdoor_scene_ignored_when_indoor(self):
        positive, _, _, _ = run(场景类型="室内", 室内场景="书店", 室外场景="海边 / 沙滩")
        self.assertIn("bookstore", positive)
        self.assertNotIn("beach", positive)

    def test_extra_text_appended(self):
        positive, _, _, _ = run(额外描述="shot on 85mm, soft haze")
        self.assertIn("shot on 85mm, soft haze", positive)

    def test_detail_level_changes_wording(self):
        low, _, _, _ = run(细节密度=1)
        high, _, _, _ = run(细节密度=10)
        self.assertIn("minimal", low)
        self.assertIn("intricate", high)

    def test_values_are_chinese_labels_only(self):
        positive, paint, negative, info = run(seed=3)
        for token in ("body painting", "adult woman"):
            self.assertIn(token, positive)
        # 复合分类 id（带下划线）不应泄漏进提示词；单词 id（如 irezumi）本身是正常描述词
        for key in S.STYLE_ORDER:
            if "_" in key:
                self.assertNotIn(key, positive)

    def test_all_styles_build_cleanly(self):
        for label in S.STYLE_LABELS:
            values = {("彩绘种类-%s" % r): "关闭" for r in S.REGION_NAMES}
            values["生成模式"] = "逐部位手选"
            values["彩绘种类-背部"] = label
            positive, paint, negative, info = run(**values)
            self.assertIn("the back", positive)
            self.assertTrue(paint.endswith("."), label)
            self.assertNotIn("None", positive)


# --- 角度 --------------------------------------------------------------
    def test_angle_off_by_default(self):
        positive, _, _, info = run()
        for text in S.ANGLES.values():
            if text:
                self.assertNotIn(text, positive)
        self.assertEqual(json.loads(info)["人物"].split(" / ")[-1], "角度 不指定")

    def test_angle_options_exact(self):
        self.assertEqual(list(S.ANGLES), [
            "不指定", "随机", "上仰 5 度", "上仰 8 度", "上仰 15 度", "上仰 25 度",
            "平视 0 度", "下俯 30 度", "下俯 40 度", "下俯 55 度", "下俯 70 度",
        ])
        self.assertEqual(len(S.ANGLE_UP), 4)
        self.assertEqual(len(S.ANGLE_DOWN), 4)
        self.assertEqual(len(S.ANGLE_SAFE), 6)
        self.assertNotIn("平视 0 度", S.ANGLE_SAFE)
        self.assertNotIn("上仰 25 度", S.ANGLE_SAFE)
        self.assertNotIn("下俯 70 度", S.ANGLE_SAFE)

    def test_angle_all_options_build(self):
        for label, text in S.ANGLES.items():
            positive, _, _, info = run(角度=label)
            if text:
                self.assertIn(text, positive, label)
                self.assertIn("角度 " + label, json.loads(info)["人物"])

    def test_angle_goes_after_view(self):
        positive, _, _, _ = run(视角="正面", 角度="上仰 8 度")
        head = positive.split(". ")[0]
        self.assertIn("front view, the camera tilted up about eight degrees", head)

    def test_angle_warnings(self):
        _, _, _, info = run(角度="平视 0 度")
        self.assertTrue(any("失败档" in t for t in json.loads(info)["提示"]))

        _, _, _, info = run(角度="上仰 25 度")
        self.assertTrue(any("安全区" in t for t in json.loads(info)["提示"]))

        _, _, _, info = run(角度="下俯 70 度")
        self.assertTrue(any("30–55°" in t for t in json.loads(info)["提示"]))

    def test_angle_direction_conflicts(self):
        _, _, _, info = run(角度="上仰 8 度", 视角="高角度")
        self.assertTrue(any("互相抵消" in t for t in json.loads(info)["提示"]))

        _, _, _, info = run(角度="下俯 40 度", 视角="低角度")
        self.assertTrue(any("互相抵消" in t for t in json.loads(info)["提示"]))

        # 同向不报冲突
        _, _, _, info = run(角度="上仰 8 度", 视角="低角度")
        self.assertFalse(any("互相抵消" in t for t in json.loads(info)["提示"]))

    def test_angle_no_lock_phrases(self):
        # 角度只写方向，不携带任何走光锁定/负向词（那属于取景维）
        for label, text in S.ANGLES.items():
            if not text:
                continue
            positive, _, negative, _ = run(角度=label)
            self.assertNotIn("visible from this low angle", positive)
            self.assertNotIn("up-skirt", negative)


if __name__ == "__main__":
    unittest.main(verbosity=2)