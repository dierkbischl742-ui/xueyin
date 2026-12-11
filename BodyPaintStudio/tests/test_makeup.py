# -*- coding: utf-8 -*-
"""妆发扩展（整体妆容预设 / 底妆质感 / 眼影色系 / 发色模式 / 发色色调）离线测试。

    python tests/test_makeup.py
"""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import studio_spec as S                                   # noqa: E402
import builder                                            # noqa: E402
from paint_data import (MAKEUP_PRESETS, MAKEUP_BASE,      # noqa: E402
                        EYESHADOWS, HAIR_MODES, HAIR_UNDERTONES)

NEW_FIELDS = ("整体妆容预设", "底妆质感", "眼影色系", "发色模式", "发色色调")


def run(**kwargs):
    values = S.defaults()
    values.update(kwargs)
    return builder.generate(values)


class MakeupFieldTest(unittest.TestCase):
    def test_fields_exist_in_model_section(self):
        model = [s for s in S.SECTIONS if s["id"] == "model"][0]
        names = [cell[0] for row in model["rows"] for cell in row]
        for name in NEW_FIELDS:
            self.assertIn(name, S.FIELDS, name)
            self.assertIn(name, names, "%s 应该落在「人物」分组里" % name)

    def test_options_have_random_and_unspecified(self):
        for name in NEW_FIELDS:
            options = S.FIELDS[name]["options"]
            self.assertEqual(options[:2], ["随机", "不指定"], name)

    def test_option_counts(self):
        self.assertEqual(len(S.FIELDS["整体妆容预设"]["options"]), len(MAKEUP_PRESETS) + 2)
        self.assertEqual(len(S.FIELDS["底妆质感"]["options"]), len(MAKEUP_BASE) + 2)
        self.assertEqual(len(S.FIELDS["眼影色系"]["options"]), len(EYESHADOWS) + 2)
        self.assertEqual(len(S.FIELDS["发色模式"]["options"]), len(HAIR_MODES) + 2)
        self.assertEqual(len(S.FIELDS["发色色调"]["options"]), len(HAIR_UNDERTONES) + 2)

    def test_default_unspecified_is_silent(self):
        positive, _, _, info = run()
        self.assertNotIn("Makeup:", positive)
        self.assertNotIn("hair with", positive)
        self.assertIn("不指定", json.loads(info)["妆发"])

    def test_preset_builds_makeup_sentence(self):
        positive, _, _, info = run(整体妆容预设="清透裸粉妆")
        self.assertIn("Makeup: " + MAKEUP_PRESETS["清透裸粉妆"] + ".", positive)
        self.assertIn("清透裸粉妆", json.loads(info)["妆发"])

    def test_base_and_eyeshadow_join_with_and(self):
        positive, _, _, _ = run(底妆质感="水润光泽", 眼影色系="香槟细闪")
        self.assertIn("Makeup: " + MAKEUP_BASE["水润光泽"] + " and " + EYESHADOWS["香槟细闪"] + ".", positive)

    def test_all_entries_build(self):
        for label, text in MAKEUP_PRESETS.items():
            positive, _, _, _ = run(整体妆容预设=label)
            self.assertIn(text, positive, label)
        for label, text in MAKEUP_BASE.items():
            positive, _, _, _ = run(底妆质感=label)
            self.assertIn(text, positive, label)
        for label, text in EYESHADOWS.items():
            positive, _, _, _ = run(眼影色系=label)
            self.assertIn(text, positive, label)
        for label, text in HAIR_UNDERTONES.items():
            positive, _, _, _ = run(发色模式="进阶染发", 发色色调=label)
            self.assertIn("hair with " + text, positive, label)

    def test_random_resolves_into_tables(self):
        for name, table in (("整体妆容预设", MAKEUP_PRESETS),
                            ("底妆质感", MAKEUP_BASE),
                            ("眼影色系", EYESHADOWS)):
            seen = set()
            for seed in range(500):
                _, _, _, info = run(seed=seed, **{name: "随机"})
                picked = json.loads(info)["妆发"].split(" / ")[
                    ("整体妆容预设", "底妆质感", "眼影色系").index(name)].split(" ", 1)[1]
                self.assertIn(picked, table, "%s 随机抽到了表外的 %s" % (name, picked))
                seen.add(picked)
            self.assertEqual(len(seen), len(table), "%s 的随机应覆盖全部取值" % name)

    def test_hair_mode_gates_undertone(self):
        positive, _, _, info = run(发色模式="基础发色", 发色色调="灰调")
        self.assertNotIn("hair with", positive)
        tips = json.loads(info)["提示"]
        self.assertTrue(any("基础发色" in t and "忽略" in t for t in tips), tips)

        positive, _, _, info = run(发色模式="进阶染发", 发色色调="灰调")
        self.assertIn("hair with " + HAIR_UNDERTONES["灰调"], positive)
        self.assertEqual(json.loads(info)["妆发"].split("发色色调 ")[1], "灰调")

    def test_hair_mode_advanced_without_undertone_warns(self):
        _, _, _, info = run(发色模式="进阶染发", 发色色调="不指定")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("进阶染发" in t and "不指定" in t for t in tips), tips)

    def test_hair_mode_random_covers_both(self):
        seen = set()
        for seed in range(40):
            _, _, _, info = run(seed=seed, 发色模式="随机")
            picked = json.loads(info)["妆发"].split("发色模式 ")[1].split(" / ")[0]
            self.assertIn(picked, HAIR_MODES)
            seen.add(picked)
        self.assertEqual(len(seen), len(HAIR_MODES))

    def test_preset_plus_details_warns(self):
        _, _, _, info = run(整体妆容预设="自然裸妆", 眼影色系="暖棕色")
        tips = json.loads(info)["提示"]
        self.assertTrue(any("整体妆容预设" in t and "不指定" in t for t in tips), tips)

    def test_makeup_sits_after_person_before_paint(self):
        positive, _, _, _ = run(整体妆容预设="明艳红唇妆")
        head = positive.index("body painting photography of")
        self.assertLess(head, positive.index("Makeup: "))
        self.assertLess(positive.index("Makeup: "), positive.index(MAKEUP_PRESETS["明艳红唇妆"]))
        self.assertLess(positive.index("Makeup: "), positive.index("body painting, "))


if __name__ == "__main__":
    unittest.main(verbosity=2)
