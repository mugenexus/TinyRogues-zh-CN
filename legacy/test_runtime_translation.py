import json
import re
import unittest

from audit_runtime_coverage import ROOT, flatten_decorated_ascii_runs, is_structured, load_pairs, visible
from audit_runtime_residuals import (
    apply_fragments,
    is_typing_prefix,
    load_exact,
    load_regex_pairs,
    load_visible_exact,
    residual_words,
    translate,
    translate_until_stable,
)


class RuntimeTranslationTest(unittest.TestCase):
    def test_live_cards_preserve_values_and_icons_without_english(self):
        cases = json.loads((ROOT / "testdata/runtime_cards.json").read_text(encoding="utf-8"))
        exact = load_exact()
        visible_exact = load_visible_exact(exact)
        regexes = load_regex_pairs()
        fragments = sorted(load_pairs(ROOT / "runtime_fragments_zh.txt"), key=lambda pair: -len(pair[0]))
        structured = sorted(
            fragments + load_pairs(ROOT / "runtime_item_fragments_zh.txt"), key=lambda pair: -len(pair[0])
        )
        numbers = re.compile(r"[+-]?\d+(?:\.\d+)?%?")
        sprites = re.compile(r"<sprite\b[^>]+>")
        expected = {
            "sheriff": ("正午时分", "枪械和火炮", "警长腰带", "警长靴", "幸运命中"),
            "brawler": ("每有一个单位", "威力", "上限", "同伴和敌人"),
            "circus": ("马戏团聚光灯", "小丑服", "对所有敌人施加"),
            "snowburn": ("雪灼",),
            "vitamin": ("维生素",),
            "pyromancer": ("火焰法师",),
            "falcon": ("猎鹰", "升级等级", "敏捷"),
            "falcon_scaling": ("猎鹰", "属性加成", "敏捷"),
        }
        for name, (component, original, mixed) in cases.items():
            for source in (original, mixed):
                variants = [source]
                if name == "sheriff":
                    variants.append(
                        source.replace(">55</color>/82", ">61</color>/97")
                        .replace("+25%", "+32.5%")
                        .replace("+100%", "+150%")
                        .replace('#808080><sprite name="SubArrowGrey">Sheriff',
                                 '#00B824><sprite name="SubArrowGreen">Sheriff')
                    )
                if name == "brawler":
                    variants.append(source.replace("+20", "+40").replace("+100", "+120"))
                for variant in variants:
                    with self.subTest(name=name, source=variant):
                        result = translate_until_stable(
                            component, variant, exact, visible_exact, regexes, fragments, structured
                        )
                        self.assertEqual(residual_words(result), [])
                        self.assertEqual(numbers.findall(visible(result)), numbers.findall(visible(variant)))
                        self.assertEqual(sprites.findall(result), sprites.findall(variant))
                        for text in expected[name]:
                            self.assertIn(text, result)

    def test_completed_dynamic_dialogue_excludes_only_its_typing_prefix(self):
        completed = {'ugh, a "round shield"? i offer 3 gold.'}
        self.assertTrue(is_typing_prefix("Text", 'Ugh, a "<color=#808080>Roun</color>', completed))
        self.assertFalse(is_typing_prefix("Text", 'Ugh, a "Knight Helmet"?', completed))
        self.assertFalse(is_typing_prefix("Text", next(iter(completed)), completed))

    def test_grenadier_preserves_interval_and_damage(self):
        source = (
            "<color=#00E61A>Every 4 seconds </color> <color=#A61FFF>trigger</color> "
            "a <color=#E03D00>Grenade\u00a0Throw</color> that deals "
            "<color=#00E61A>565\u00a0to\u00a0717</color>\u00a0"
            "<color=#E03D00>Explosion Damage</color>. <color=#808080>[<color=#A61FFF>Tick</color>]</color>"
        )
        result = translate("Trait Description", source, {}, {}, load_regex_pairs(), [], [])
        self.assertIn("每 4 秒", result)
        self.assertIn("565 至 717", result)
        self.assertIn("投掷手榴弹", result)
        self.assertNotIn("Grenade", result)

    def test_status_details_use_structured_translation(self):
        source = "<color=#FF2666>Berserk</color>\n•Duration: 8 seconds\n•Max Stacks: 1"
        self.assertTrue(is_structured("Effect Details", source))
        fragments = load_pairs(ROOT / "runtime_fragments_zh.txt")
        fragments.sort(key=lambda pair: len(pair[0]), reverse=True)
        result = translate("Effect Details", source, {}, {}, [], [], fragments)
        self.assertEqual(result, "<color=#FF2666>狂暴</color>\n•持续时间： 8 秒\n•最大层数： 1")

    def test_only_explicit_per_level_conditions_are_translated_as_per_level(self):
        fragments = load_pairs(ROOT / "runtime_item_fragments_zh.txt")
        fragments.sort(key=lambda pair: len(pair[0]), reverse=True)
        for source, expected in (
            ("Deals 25", "造成25"),
            ("Gains +10%", "获得+10%"),
            ("Deals <color=#00E61A>25</color> Damage per Level.",
             "造成<color=#00E61A>25</color>伤害（每级）。"),
            ("Gains <color=#00E61A>+10%</color> Range per Level.",
             "获得<color=#00E61A>+10%</color>射程（每级）。"),
            ("<color=#00E61A>+10%</color>per Level.",
             "<color=#00E61A>+10%</color>（每级）。"),
        ):
            with self.subTest(source=source):
                self.assertEqual(apply_fragments(source, fragments), expected)

    def test_pocket_magic_preserves_dynamic_interval(self):
        exact = load_exact()
        regexes = load_regex_pairs()
        for interval, attack, weapon, tick in (
            ("Every 1 second ", "Attack", "Weapon", "Tick"),
            ("Every\u00a02.5\u00a0seconds", "Attack", "Weapon", "Tick"),
            ("每 2.5 秒", "攻击", "武器", "周期"),
        ):
            with self.subTest(interval=interval):
                source = (
                    f"<size=100%><color=#00E61A>{interval}</color> "
                    f"<color=#A61FFF>trigger</color> an <color=#A61FFF>{attack}</color>"
                    f" of a random Wand or Staff <color=#A61FFF>{weapon}</color> in your Inventory."
                    f"<color=#808080>\n({weapon} Enchantments will not apply.)</color>"
                    f" <color=#808080>[<color=#A61FFF>{tick}</color>]</color></size>"
                )
                expected_seconds = "1" if "1" in interval else "2.5"
                expected = (
                    f"<size=100%><color=#00E61A>每 {expected_seconds} 秒</color>"
                    "<color=#A61FFF>触发</color>一次背包中随机魔杖或法杖武器的"
                    "<color=#A61FFF>攻击</color>。<color=#808080>\n（武器附魔不生效。）</color>"
                    " <color=#808080>[<color=#A61FFF>周期</color>]</color></size>"
                )
                self.assertEqual(translate("Trait Description", source, exact, {}, regexes, [], []), expected)

    def test_rainbow_label_keeps_nonbreaking_separator(self):
        source = "".join(f"<color=#123456>{part}</color>" for part in ("C", "o", "a", "t", "l", "\u00a0", "B", "u", "r", "s", "t"))
        self.assertEqual(flatten_decorated_ascii_runs(source), "Coatl\u00a0Burst")


if __name__ == "__main__":
    unittest.main()
