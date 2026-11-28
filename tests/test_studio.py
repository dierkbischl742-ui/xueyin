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
                    self.assertIn(name, S.FIELDS, "%s 不在 FIELDS 里" % name)
                    self.assertIn(span, (1, 2))
                    seen.append(name)
        self.assertEqual(len(seen), len(set(seen)), "面板里有重复字段")
        self.assertEqual(set(seen), set(S.FIELDS), "有字段没进面板或有面板字段没定义")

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
        self.assertEqual(len(S.STYLE_ORDER), 35)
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

    def test_body_random_resolves(self):
        seen = set()
        for seed in range(80):
            positive, _, _, info = run(身材="随机", seed=seed)
            body = json.loads(info)["人物"].split(" / ")[2]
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
            tone = json.loads(info)["人物"].split(" / ")[3]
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


if __name__ == "__main__":
    unittest.main(verbosity=2)