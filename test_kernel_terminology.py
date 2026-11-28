import csv
from pathlib import Path
import struct
import unittest

from kernel_missing_translations import check_controls, MISSING_LITERAL_EDITS
from kernel_terminology import TERM_LITERAL_EDITS, TERM_RESOURCE_EDITS, TERM_ASSET_EDITS, TERM_FIELD_COUNT, patch_term_raw


class TerminologyTest(unittest.TestCase):
    def test_tick_term_matches_legacy_glossary_and_keeps_controls(self):
        with Path(__file__).with_name('translations_zh.csv').open(encoding='utf-8-sig', newline='') as f:
            legacy = {r['translation_zh'] for r in csv.DictReader(f) if r['source_text'] == 'Tick Speed'}
        self.assertEqual(legacy, {'触发频率'})
        edits = [(old, new) for old, new in TERM_LITERAL_EDITS.values()]
        edits += [(old, new) for rows in TERM_RESOURCE_EDITS.values() for old, new, _ in rows]
        edits += [(old, new) for objs in TERM_ASSET_EDITS.values() for rows in objs.values() for old, new, _ in rows]
        self.assertEqual(TERM_FIELD_COUNT, 54)
        for old, new in edits:
            check_controls(old, new)
            self.assertIn('触发频率', new)
            self.assertNotIn('结算速度', new)

    def test_raw_patch_preserves_unrelated_bytes_and_rejects_wrong_sources(self):
        def encode(s):
            data=s.encode('utf8')
            return struct.pack('<I', len(data))+data+b'\0'*(-len(data)%4)
        raw=b'HEAD'+encode('结算速度')+b'TAIL'
        edits=(('结算速度', '触发频率', 1),)
        self.assertEqual(patch_term_raw(raw, edits), b'HEAD'+encode('触发频率')+b'TAIL')
        for invalid in (b'X'+raw, raw+encode('结算速度'), b'HEAD'+encode('其他术语')+b'TAIL'):
            with self.assertRaises(ValueError):patch_term_raw(invalid, edits)

    def test_contextual_save_and_trait_prompts(self):
        self.assertIn('正式版', MISSING_LITERAL_EDITS[4259][1])
        self.assertNotIn('实时数据', MISSING_LITERAL_EDITS[4259][1])
        self.assertIn('存档槽', MISSING_LITERAL_EDITS[4776][1])
        self.assertEqual(MISSING_LITERAL_EDITS[9409][1], '选择一个要移除的特质')


if __name__ == '__main__':
    unittest.main()
