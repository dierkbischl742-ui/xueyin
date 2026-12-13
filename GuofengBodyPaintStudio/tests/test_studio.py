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




class AdultIsolationTest(unittest.TestCase):
    """「情趣场景」档必须隔离在 adult_sensual_data.py 里，默认关闭时不加载、不输出。"""

    def _forget_adult_module(self):
        for name in list(sys.modules):
            if name.endswith("adult_sensual_data"):
                del sys.modules[name]

    def test_disabled_by_default_never_imports_adult_module(self):
        self._forget_adult_module()
        positive, fragment, negative, info = generate({})
        loaded = [m for m in sys.modules if m.endswith("adult_sensual_data")]
        self.assertFalse(loaded, "开关关闭时不应导入成人向数据模块：%s" % loaded)
        for token in ("velvet daybed", "candlelight as the only source", "silk sleep mask",
                      "explicit genital detail"):
            self.assertNotIn(token, positive + fragment + negative)
        self.assertIn("情趣场景（特选）：关闭", info)

    def test_enabled_pulls_adult_module(self):
        positive, _, negative, info = generate({"情趣开关": "开启", "情趣场景": "烛光房间",
                                                 "情趣氛围": "缱绻旖旎", "情趣道具": "羽毛"})
        self.assertIn("in a room lit only by candlelight", positive)
        self.assertIn("explicit genital detail", negative)
        self.assertIn("情趣场景（特选）", info)

if __name__ == "__main__":
    unittest.main(verbosity=2)