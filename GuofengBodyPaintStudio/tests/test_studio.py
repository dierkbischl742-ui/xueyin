# -*- coding: utf-8 -*-
"""国风人体彩绘 · Studio —— 离线单测（不依赖 ComfyUI）

    python -m pytest tests -q     或     python tests/test_studio.py
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import guofeng_studio_data as D  # noqa: E402
import guofeng_studio_spec as S  # noqa: E402
from builder import DEFAULT_SELECTION, generate  # noqa: E402


class SchemaTest(unittest.TestCase):
    def test_default_always_in_options(self):
        """控件默认值必须落在下拉选项里，否则 ComfyUI 载入工作流会报错。"""
        for name, value in DEFAULT_SELECTION.items():
            if name in ("附加描述", "seed"):
                continue
            spec = S.FIELDS[name]
            if spec["type"] == "combo":
                self.assertIn(value, spec["options"], "%s 默认值不在选项里：%r" % (name, value))
            elif spec["type"] == "int":
                self.assertTrue(spec["min"] <= value <= spec["max"], name)

    def test_all_section_fields_exist(self):
        for section in S.SECTIONS:
            for row in section["rows"]:
                self.assertEqual(sum(span for _, span in row), S.GRID_COLUMNS,
                                 "%s 行宽不是 4 列：%r" % (section["id"], row))
                for name, _ in row:
                    self.assertTrue(name in S.FIELDS or name in S.FRONTEND_FIELDS,
                                    "面板字段未定义：%s" % name)

    def test_every_field_is_placed(self):
        placed = {name for section in S.SECTIONS for row in section["rows"] for name, _ in row}
        missing = set(S.FIELDS) - placed
        self.assertFalse(missing, "字段没排进面板：%s" % sorted(missing))

    def test_widget_schema_shape(self):
        req = S.widget_schema()
        self.assertEqual(list(req)[0], list(S.FIELDS)[0])
        combo = req["国风流派"][0]
        self.assertIn("水墨国画", combo)
        self.assertEqual(req["细节密度"][0], "INT")
        self.assertEqual(req["附加描述"][0], "STRING")

    def test_every_combo_has_random(self):
        """每个下拉都必须有「随机」（彩绘种类用「随机图案」等效）。"""
        for name, spec in S.FIELDS.items():
            if spec["type"] != "combo":
                continue
            self.assertTrue(D.RANDOM in spec["options"] or D.RANDOM_PATTERN in spec["options"],
                            "%s 缺少随机选项" % name)

    def test_pose_libraries_complete(self):
        """四份姿势清单各自独立成表，且下拉里都有「不指定 / 随机」。"""
        self.assertEqual(len(D.POSES_FITNESS), 35)
        self.assertEqual(len(D.POSES_GYMNASTICS), 30)
        self.assertEqual(len(D.POSES_SPLIT), 16)
        self.assertEqual(len(D.FUSION_POSE_EN), 33)
        self.assertEqual(len(D.POSES_FUSION), 99)
        for name, expected in (("健身姿势", 35), ("体操姿势", 30),
                               ("一字马姿势", 16), ("融合姿势", 99)):
            options = S.FIELDS[name]["options"]
            self.assertEqual(options[0], D.UNSET)
            self.assertEqual(options[1], D.RANDOM)
            self.assertEqual(len(options), expected + 2)

    def test_paint_regions_complete(self):
        self.assertEqual(len(D.REGION_NAMES), 16)
        for region in D.REGION_NAMES:
            name = "彩绘种类-%s" % region
            self.assertIn(name, S.FIELDS)
            self.assertIn(D.RANDOM_PATTERN, S.FIELDS[name]["options"])
            self.assertIn("青花龙纹", S.FIELDS[name]["options"])


class BuilderTest(unittest.TestCase):
    def test_defaults_build(self):
        positive, fragment, negative, info = generate({})
        self.assertIn("body painting", positive)
        self.assertIn("painted on", fragment)
        self.assertIn("distorted anatomy", negative)
        self.assertIn("国风人体彩绘", info)

    def test_seed_reproducible(self):
        values = {"seed": 1234, "氛围感觉": D.RANDOM, "国风流派": D.RANDOM}
        first = generate(values)[0]
        second = generate(values)[0]
        self.assertEqual(first, second)

    def test_different_seed_changes_random(self):
        a = generate({"seed": 1, "氛围感觉": D.RANDOM})[0]
        b = generate({"seed": 999, "氛围感觉": D.RANDOM})[0]
        self.assertNotEqual(a, b)

    def test_manual_regions_only(self):
        values = {k: v for k, v in DEFAULT_SELECTION.items()}
        for region in D.REGION_NAMES:
            values["彩绘种类-%s" % region] = "关闭"
        values.update({"生成模式": "逐部位手选", "彩绘种类-背部": "青花龙纹"})
        positive, fragment, _, _ = generate(values)
        self.assertIn("cobalt blue-and-white dragon", fragment)
        self.assertIn("the whole back", fragment)
        self.assertNotIn("the shoulders", fragment)

    def test_random_count_limits_regions(self):
        values = {k: v for k, v in DEFAULT_SELECTION.items()}
        for region in D.REGION_NAMES:
            values["彩绘种类-%s" % region] = D.RANDOM_PATTERN
        values.update({"生成模式": "自动随机部位", "随机部位数": 3, "seed": 7})
        _, fragment, _, _ = generate(values)
        self.assertEqual(len([p for p in fragment.split(", ") if "painted on" in p]), 3)

    def test_sensual_switch_swaps_guard(self):
        base = {k: v for k, v in DEFAULT_SELECTION.items()}
        base["艺术向保护"] = "开启"
        off = generate(base)[2]
        self.assertIn("lingerie", off)
        on = dict(base, 情趣开关="开启", 情趣场景="烛光房间")
        neg = generate(on)[2]
        self.assertNotIn("lingerie", neg)
        self.assertIn("pornography", neg)
        pos = generate(on)[0]
        self.assertIn("candlelight", pos)

    def test_scene_and_mood_are_independent(self):
        positive = generate({"场景类型": "国风室外", "国风室外": "竹林深处",
                             "氛围感觉": "禅意空灵"})[0]
        self.assertIn("bamboo grove", positive)
        self.assertIn("zen ethereal mood", positive)

    def test_frame_note(self):
        _, _, _, info = generate({"构图尺寸": "9:16竖构图"})
        self.assertIn("864x1536", info)

    def test_preset_merge_keeps_user_choice(self):
        positive = generate({"模板": "竹林水墨仙子"})[0]
        self.assertIn("bamboo grove", positive)
        overridden = generate({"模板": "竹林水墨仙子", "国风室外": "梅园"})[0]
        self.assertIn("plum garden", overridden)

    def _all_random_values(self, seed):
        values = dict(DEFAULT_SELECTION)
        for name, spec in S.FIELDS.items():
            if spec["type"] == "combo" and D.RANDOM in spec["options"]:
                values[name] = D.RANDOM
        values["seed"] = seed
        return values

    def test_full_random_is_reproducible(self):
        values = self._all_random_values(424242)
        self.assertEqual(generate(values)[0], generate(values)[0])

    def test_full_random_changes_with_seed(self):
        a = generate(self._all_random_values(1))[0]
        b = generate(self._all_random_values(2))[0]
        self.assertNotEqual(a, b)

    def test_random_switch_resolves_and_guards(self):
        for seed in range(6):
            values = self._all_random_values(seed)
            positive, _, negative, info = generate(values)
            if "情趣档位" in info:          # 情趣场景开启（参数说明只在开启时写档位）
                self.assertIn("pornography", negative)
                self.assertNotIn("lingerie", negative)
            else:
                self.assertIn("情趣场景（特选）：关闭", info)
            self.assertTrue(positive)

    def test_random_preset_picks_builtin(self):
        _, _, _, info = generate({"模板": D.RANDOM, "seed": 3})
        self.assertRegex(info, r"方案：(?!自定义)")

    def test_pose_library_enters_prompt(self):
        positive = generate({"健身姿势": "深蹲", "体操姿势": "燕式平衡",
                             "一字马姿势": "空中一字马"})[0]
        self.assertIn("barbell back squat", positive)
        self.assertIn("arabesque", positive)
        self.assertIn("aerial split", positive)

    def test_fusion_act_gated_by_sensual_switch(self):
        label = "空中一字马·阴道"
        off = generate({"融合姿势": label})[0]
        self.assertIn("aerial split", off)
        self.assertNotIn("erect penis", off)
        on = generate({"融合姿势": label, "情趣开关": "开启"})[0]
        self.assertIn("erect penis", on)

    def test_pose_libraries_random(self):
        values = {"健身姿势": D.RANDOM, "体操姿势": D.RANDOM,
                  "一字马姿势": D.RANDOM, "融合姿势": D.RANDOM, "seed": 99}
        first = generate(values)[0]
        self.assertEqual(first, generate(values)[0])
        self.assertIn("随机命中", generate(values)[3])

    def test_photo_mode_is_fully_isolated(self):
        """写真：正向不出现任何彩绘词，彩绘片段必须为空，负向不带彩绘专属词。"""
        cases = [
            {},                                      # 默认（含 4 个随机图案部位）
            {"载体": "青花人体彩绘", "国风题材": "青花龙纹",
             "道教图式": "太极阴阳鱼", "配色": "青花蓝", "技法": "细笔勾线"},
            {"模板": "满背朝元图式"},
            {"构图": "脊柱中轴对称", "留白": "留白50%", "金饰": "少量金点缀", "文字": "仅印章式小印"},
        ]
        for extra in cases:
            values = dict(extra, 出图类型="写真", seed=7)
            positive, fragment, negative, info = generate(values)
            self.assertEqual(fragment, "", "写真模式彩绘片段必须为空：%r" % extra)
            for word in ("body painting", "painted on", "body art", "cobalt",
                         "taiji", "peony", "ink wash", "brushwork", "unrolled scroll",
                         "unpainted skin", "matte gold", "seal mark",
                         "Azure Dragon", "trigrams", "procession of Taoist deities"):
                self.assertNotIn(word, positive,
                                 "写真正向混入彩绘词 %r：%r" % (word, extra))
            self.assertIn("photograph of a real person", positive)
            self.assertIn("body paint", negative)          # 反向里反而要压掉彩绘
            self.assertIn("写真模式", info)

    def test_paint_mode_still_paints(self):
        values = {"出图类型": "彩绘", "彩绘种类-背部": "青花龙纹", "生成模式": "逐部位手选"}
        positive, fragment, negative, info = generate(values)
        self.assertIn("body painting", positive)
        self.assertIn("painted on the whole back", fragment)
        self.assertNotIn("body paint,", negative)

    def test_photo_mode_toggle_only_changes_paint(self):
        """两种出图类型下，人物 / 场景 / 氛围 这些非彩绘项应当一致。"""
        base = {"人物": "东方成年男性",
                "国风室外": "竹林深处", "氛围感觉": "禅意空灵"}
        paint = generate(dict(base, 出图类型="彩绘"))[0]
        photo = generate(dict(base, 出图类型="写真"))[0]
        for piece in ("an adult East Asian man",
                      "deep inside a bamboo grove", "zen ethereal mood"):
            self.assertIn(piece, paint)
            self.assertIn(piece, photo)


if __name__ == "__main__":
    unittest.main(verbosity=2)