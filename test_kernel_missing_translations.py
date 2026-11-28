import struct
import unittest

from kernel_missing_translations import (
    MISSING_LITERAL_EDITS, MISSING_RESOURCE_EDITS, check_controls,
    patch_literal_data, read_literals, MISSING_DIALOGUE_EDITS, patch_dialogue_script, merge_literal_edits,
)
from check_kernel_translation import residual_reason, safe_path, serialized_strings
from pathlib import Path
import json
from kernel_tooltip_clarity import LETHAL_LITERAL_EDIT, PERCENTAGE_RESOURCE_PAIRS


def metadata(values):
    encoded = [s.encode('utf-8') for s in values]
    table = bytearray()
    content = bytearray()
    for value in encoded:
        table.extend(struct.pack('<II', len(value), len(content)))
        content.extend(value)
    return struct.pack('<6I', 0xFAB11BAF, 31, 24, len(table), 24 + len(table), len(content)) + table + content


class KernelMissingTranslationTest(unittest.TestCase):
    def test_only_the_reviewed_lethal_sentence_can_change_numeric_format(self):
        check_controls(*LETHAL_LITERAL_EDIT)
        for changed in (LETHAL_LITERAL_EDIT[1].replace('1%', '2%'),
                        LETHAL_LITERAL_EDIT[1].replace('{0:0.##%}', '{1:0.##%}')):
            with self.assertRaises(ValueError):
                check_controls(LETHAL_LITERAL_EDIT[0], changed)
        for old, new in PERCENTAGE_RESOURCE_PAIRS:
            check_controls(old, new)
            with self.assertRaises(ValueError):
                check_controls(old, new.replace('(+x0%', '(+x1%'))

    def test_follow_up_edits_keep_the_original_build_baseline(self):
        self.assertEqual(merge_literal_edits({1: ('English', '原译「')}, {1: ('原译「', '原译“')}),
                         {1: ('English', '原译“')})
        with self.assertRaises(ValueError):
            merge_literal_edits({1: ('English', '原译')}, {1: ('其他版本', '新译')})
    def test_dialogue_replacements_preserve_other_values_bom_and_format(self):
        values = {key: pair[0] for key, pair in MISSING_DIALOGUE_EDITS.items()}
        values['untouched'] = '原有中文 {0}'
        source = '\ufeff' + json.dumps(values, ensure_ascii=False, indent=2)
        result = patch_dialogue_script(source)
        self.assertTrue(result.startswith('\ufeff{\n  '))
        expected = {key: pair[1] for key, pair in MISSING_DIALOGUE_EDITS.items()}
        expected['untouched'] = values['untouched']
        self.assertEqual(json.loads(result.lstrip('\ufeff')), expected)
        with self.assertRaises(ValueError):
            patch_dialogue_script(result)

    def test_patch_preserves_all_other_literals_and_header(self):
        source = metadata(['internal_id', 'Choose\n伙伴 {0}', 'untouched\x00binary'])
        edits = {1: ('Choose\n伙伴 {0}', '选择\n伙伴 {0}')}
        result = patch_literal_data(source, edits)
        self.assertEqual(read_literals(result), [b'internal_id', '选择\n伙伴 {0}'.encode(), b'untouched\x00binary'])
        self.assertEqual(source[:20], result[:20])
        self.assertEqual(result[len(source):], '选择\n伙伴 {0}'.encode())

    def test_wrong_baseline_and_out_of_bounds_are_rejected(self):
        source = metadata(['Summon'])
        with self.assertRaises(ValueError):
            patch_literal_data(source, {0: ('Other', '召唤')})
        corrupt = bytearray(source)
        struct.pack_into('<I', corrupt, 28, 99999)
        with self.assertRaises(ValueError):
            read_literals(corrupt)
        with self.assertRaises(ValueError):
            read_literals(b'bad')
        with self.assertRaises(ValueError):
            patch_literal_data(source + b'trailing', {0: ('Summon', '召唤')})

    def test_missing_controls_numbers_and_duplicate_icons_are_rejected(self):
        for old, new in [('{0}', '{1}'), ('\nText', '文本'), ('[[all]]', '全部'),
                         ('<sprite name=Gold>' * 2, '<sprite name=Gold>'),
                         ('+25%', '+20%'), ('(duration)', ''), ('1000', '100')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check_controls(old, new)

    def test_all_reviewed_edits_preserve_controls(self):
        for old, new in MISSING_LITERAL_EDITS.values():
            check_controls(old, new)
        for edits in MISSING_RESOURCE_EDITS.values():
            for old, new, _ in edits:
                check_controls(old, new)
        for old, new in MISSING_DIALOGUE_EDITS.values():
            check_controls(old, new)

    def test_scanner_handles_utf8_alignment_and_ignores_binary_noise(self):
        raw = b'\xff' * 4
        for text in ('internal name', '奖励[[all]]', '1000 金币'):
            encoded = text.encode()
            raw += struct.pack('<I', len(encoded)) + encoded + b'\0' * (-len(encoded) % 4)
        self.assertEqual([s for _, s in serialized_strings(raw, '<')],
                         ['internal name', '奖励[[all]]', '1000 金币'])

    def test_residual_detection_keeps_emphasized_english_and_ignores_sprite_names(self):
        self.assertEqual(residual_reason('你拥有[[Infinite]]金币'), 'mixed_text_review')
        self.assertIsNone(residual_reason('召唤伙伴<sprite name=Companion>'))
        self.assertIsNone(residual_reason('第10层Boss战'))
        self.assertEqual(residual_reason('Permanent'), 'english_word_review')

    def test_manifest_path_traversal_rejected(self):
        for relative in ('../outside', 'C:/outside', '/absolute', 'dir\\file', ''):
            with self.subTest(relative=relative), self.assertRaises(ValueError):
                safe_path(Path.cwd(), relative)


if __name__ == '__main__':
    unittest.main()
