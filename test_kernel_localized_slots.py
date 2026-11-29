import struct
import unittest

from kernel_missing_translations import read_literals, MISSING_LITERAL_EDITS
from kernel_localized_slots import (
    BASE_LITERAL_COUNT, UI_SLOTS, append_literal_values, append_ui_literals,
    _patch_slots, patch_native_data, pe_sections,
)
from kernel_tooltip_clarity import patch_lethal_tooltip, LETHAL_TOOLTIP_RVA, LETHAL_TOOLTIP_ADDITION
from kernel_damage_type_display import (
    _patch_display_argument, patch_damage_type_display, DISPLAY_RVA, DISPLAY_SOURCE, MAPPER_RVA,
)
from kernel_reward_choice_display import (
    _patch_choice_call, patch_reward_choice_display, CHOICE_CALL_RVA,
    CHOICE_CALL_SOURCE, EQUIPMENT_MAPPER_RVA,
)


def metadata(values):
    table, content = bytearray(), bytearray()
    for value in values:
        encoded = value.encode('utf8')
        table.extend(struct.pack('<II', len(encoded), len(content)))
        content.extend(encoded)
    return struct.pack('<6I', 0xFAB11BAF, 31, 24, len(table), 24 + len(table), len(content)) + table + content


def native_fixture():
    data = bytearray(0x500)
    data[:2] = b'MZ'
    struct.pack_into('<I', data, 60, 0x80)
    data[0x80:0x84] = b'PE\0\0'
    struct.pack_into('<HH', data, 0x84, 0x8664, 2)
    struct.pack_into('<H', data, 0x94, 240)
    struct.pack_into('<H', data, 0x98, 0x20B)
    for at, name, size, rva, raw_size, raw_offset, flags in (
        (0x188, b'.text', 256, 0x1000, 256, 0x200, 0x60000020),
        (0x1B0, b'.locdata', 8, 0x2000, 128, 0x400, 0xC0000040),
    ):
        data[at:at + 8] = name.ljust(8, b'\0')
        struct.pack_into('<4I', data, at + 8, size, rva, raw_size, raw_offset)
        struct.pack_into('<I', data, at + 36, flags)
    struct.pack_into('<Q', data, 0x400, 0xA0000001 | (3 << 1))
    refs = []
    for rva, prefix in ((0x1000, b'\x48\x8d\x0d'), (0x1008, b'\x48\x8b\x05')):
        instruction = prefix + struct.pack('<i', 0x2000 - rva - 7)
        at = 0x200 + rva - 0x1000
        data[at:at + 7] = instruction
        refs.append((rva, instruction))
    return bytes(data), ({'source_index': 3, 'old_slot_rva': 0x2000, 'references': refs},)


class LocalizedSlotsTest(unittest.TestCase):
    def test_reward_choice_redirects_only_the_equipment_formatter_call(self):
        source = b'prefix' + CHOICE_CALL_SOURCE + b'original-concat-and-reward-code'
        sections = [{'rva': CHOICE_CALL_RVA, 'raw_offset': 6,
                     'raw_size': len(source) - 6, 'flags': 0x60000020}]
        result = _patch_choice_call(source, sections)
        self.assertEqual(result[:6], source[:6])
        self.assertEqual(result[11:], source[11:])
        self.assertEqual(result[6], 0xE8)
        self.assertEqual(CHOICE_CALL_RVA + 5 + struct.unpack_from('<i', result, 7)[0], EQUIPMENT_MAPPER_RVA)
        for bad, mapping in ((result, sections), (source, []),
                             (source, [{**sections[0], 'flags': 0x40000040}])):
            with self.assertRaises(ValueError):
                _patch_choice_call(bad, mapping)
        with self.assertRaises(ValueError):
            patch_reward_choice_display(source, sections)

    def test_damage_display_reuses_mapper_without_modifying_other_instructions(self):
        source = b'prefix' + DISPLAY_SOURCE + b'original-null-check-and-array-store'
        sections = [{'rva': DISPLAY_RVA, 'raw_offset': 6,
                     'raw_size': len(source) - 6, 'flags': 0x60000020}]
        result = _patch_display_argument(source, sections)
        self.assertEqual(result[:6], source[:6])
        self.assertEqual(result[21:], source[21:])
        self.assertEqual(result[6:12], bytes.fromhex('4889e931d2e8'))
        self.assertEqual(DISPLAY_RVA + 10 + struct.unpack_from('<i', result, 12)[0], MAPPER_RVA)
        self.assertEqual(result[16:21], bytes.fromhex('4889c59090'))
        for bad, mapping in ((result, sections), (source, []),
                             (source, [{**sections[0], 'flags': 0x40000040}])):
            with self.assertRaises(ValueError):
                _patch_display_argument(bad, mapping)
        with self.assertRaises(ValueError):
            patch_damage_type_display(source, sections)

    def test_lethal_percentage_adjustment_is_guarded_and_changes_only_display_instruction(self):
        source = b'prefix' + LETHAL_TOOLTIP_ADDITION + b'combat-code-unchanged'
        section = {'rva': LETHAL_TOOLTIP_RVA, 'raw_offset': 6,
                   'raw_size': len(source) - 6, 'flags': 0x60000020}
        result = patch_lethal_tooltip(source, [section])
        self.assertEqual(result, b'prefix' + b'\x90' * 8 + b'combat-code-unchanged')
        for bad, sections in ((result, [section]), (source, []),
                              (source, [{**section, 'flags': 0x40000040}])):
            with self.assertRaises(ValueError):
                patch_lethal_tooltip(bad, sections)

    def test_appending_strings_preserves_original_protocol_descriptions(self):
        source = metadata(['Continue', 'Locked', 'unrelated'])
        result = append_literal_values(source, ['继续', '未解锁'])
        self.assertEqual(read_literals(result),
                         [b'Continue', b'Locked', b'unrelated', '继续'.encode(), '未解锁'.encode()])
        self.assertEqual(result[:8], source[:8])

    def test_version_and_shared_literal_guards(self):
        with self.assertRaises(ValueError):
            append_ui_literals(metadata(['Continue', 'Locked']))
        values = [''] * BASE_LITERAL_COUNT
        for spec in UI_SLOTS:
            self.assertNotIn(spec['source_index'], MISSING_LITERAL_EDITS)
            values[spec['source_index']] = spec['source']
        result = read_literals(append_ui_literals(metadata(values)))
        self.assertEqual(result[-len(UI_SLOTS):], [s['translation'].encode() for s in UI_SLOTS])
        self.assertEqual(result[4212], b'Continue')
        self.assertEqual(result[7303], b'Locked')
        values[7303] = 'already modified'
        with self.assertRaises(ValueError):
            append_ui_literals(metadata(values))

    def test_native_patch_keeps_original_slot_and_redirects_only_selected_reads(self):
        source, specs = native_fixture()
        result = _patch_slots(source, specs, 20)
        self.assertEqual(struct.unpack_from('<Q', result, 0x400)[0], 0xA0000001 | (3 << 1))
        self.assertEqual(struct.unpack_from('<Q', result, 0x408)[0], 0xA0000001 | (20 << 1))
        for rva, expected in specs[0]['references']:
            at = 0x200 + rva - 0x1000
            self.assertEqual(result[at:at + 3], expected[:3])
            self.assertEqual(rva + 7 + struct.unpack_from('<i', result, at + 3)[0], 0x2008)
        self.assertEqual(next(s for s in pe_sections(result) if s['name'] == '.locdata')['virtual_size'], 16)

    def test_native_signature_padding_and_hash_mismatch_are_rejected(self):
        source, specs = native_fixture()
        for at in (0x200, 0x408):
            corrupt = bytearray(source)
            corrupt[at] ^= 1
            with self.subTest(offset=at), self.assertRaises(ValueError):
                _patch_slots(bytes(corrupt), specs, 20)
        with self.assertRaises(ValueError):
            patch_native_data(source)


if __name__ == '__main__':
    unittest.main()
