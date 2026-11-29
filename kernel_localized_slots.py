"""Isolate UI formatting from shared protocol and generic number literals.

Keep original Continue/Locked/+{0} literal entries and their native slots.
Only the documented game UI instructions are redirected to new string slots.
"""
import hashlib
import struct

from kernel_missing_translations import read_literals
from kernel_tooltip_clarity import WEAPON_BONUS_FORMAT, patch_lethal_tooltip
from kernel_damage_type_display import patch_damage_type_display
from kernel_reward_choice_display import patch_reward_choice_display

NATIVE_BASE_HASH = 'a9c94ab4e8777d625ba84452f9cf4d964c586784fdbcd4f1eaff5b5043e0fc94'
BASE_LITERAL_COUNT = 19124
UI_SLOTS = (
    {'source_index': 4212, 'source': 'Continue', 'translation': '继续', 'old_slot_rva': 0x2B1BA70,
     # UI.Help_Texts.HelpTextManager.<ShowDelayed>d__40.MoveNext
     'references': ((0x74ADEE, bytes.fromhex('488d0d7b0c3d02')),
                    (0x74B13F, bytes.fromhex('488b152a093d02')))},
    {'source_index': 7303, 'source': 'Locked', 'translation': '未解锁', 'old_slot_rva': 0x2B29988,
     # Cinder_System.CinderModifier.get_Title
     'references': ((0x63EC82, bytes.fromhex('488d0dffac4e02')),
                    (0x63ECAD, bytes.fromhex('488b05d4ac4e02')))},
    {'source_index': 1366, 'source': '+{0}', 'translation': WEAPON_BONUS_FORMAT,
     'old_slot_rva': 0x2B171A0,
     # Weapons.Weapon.Name: total upgrade level minus the weapon's own level.
     # Other uses of the shared +{0} literal retain their original formatting.
     'references': ((0x3890F3, bytes.fromhex('488d0da6e07802')),
                    (0x38919D, bytes.fromhex('488b0dfcdf7802')))},
)


def append_literal_values(data, values):
    original = read_literals(data)
    _, _, table, table_size, text, text_size = struct.unpack_from('<6I', data)
    if text + text_size != len(data):
        raise ValueError('Literal data must be at EOF before appending a table')
    new_text = bytearray(data[text:text + text_size])
    new_table = bytearray(data[table:table + table_size])
    for value in values:
        encoded = value.encode('utf8')
        new_table.extend(struct.pack('<II', len(encoded), len(new_text)))
        new_text.extend(encoded)
    updated = bytearray(data)
    updated.extend(b'\0' * (-len(updated) % 4))
    table_offset = len(updated)
    updated.extend(new_table)
    text_offset = len(updated)
    updated.extend(new_text)
    struct.pack_into('<4I', updated, 8, table_offset, len(new_table), text_offset, len(new_text))
    if read_literals(updated) != original + [v.encode('utf8') for v in values]:
        raise ValueError('Appending literals changed existing values')
    return bytes(updated)


def append_ui_literals(data):
    literals = read_literals(data)
    if len(literals) != BASE_LITERAL_COUNT:
        raise ValueError('Unexpected literal count for native UI slots')
    for spec in UI_SLOTS:
        if literals[spec['source_index']] != spec['source'].encode('utf8'):
            raise ValueError('A shared literal was modified')
    return append_literal_values(data, [s['translation'] for s in UI_SLOTS])


def pe_sections(data):
    if len(data) < 64 or data[:2] != b'MZ':
        raise ValueError('Not a PE image')
    pe = struct.unpack_from('<I', data, 60)[0]
    if pe + 24 > len(data) or data[pe:pe + 4] != b'PE\0\0':
        raise ValueError('Invalid PE header')
    machine, count = struct.unpack_from('<HH', data, pe + 4)
    optional_size = struct.unpack_from('<H', data, pe + 20)[0]
    if machine != 0x8664 or optional_size < 112 or pe + 24 + optional_size + count * 40 > len(data):
        raise ValueError('Unexpected PE layout')
    if struct.unpack_from('<H', data, pe + 24)[0] != 0x20B:
        raise ValueError('Expected PE32+')
    result = []
    for index in range(count):
        at = pe + 24 + optional_size + index * 40
        name = data[at:at + 8].rstrip(b'\0').decode('ascii')
        virtual_size, rva, raw_size, raw_offset = struct.unpack_from('<4I', data, at + 8)
        flags = struct.unpack_from('<I', data, at + 36)[0]
        if raw_offset + raw_size > len(data):
            raise ValueError('PE section outside file')
        result.append({'name': name, 'header': at, 'virtual_size': virtual_size,
                       'rva': rva, 'raw_size': raw_size, 'raw_offset': raw_offset, 'flags': flags})
    return result


def _patch_slots(data, specs, first_index):
    sections = pe_sections(data)
    loc, = [s for s in sections if s['name'] == '.locdata']
    start = (loc['virtual_size'] + 7) // 8 * 8
    end = start + len(specs) * 8
    if end > loc['raw_size'] or not loc['flags'] & 0x80000000:
        raise ValueError('No writable reserved space for UI literal slots')
    if any(data[loc['raw_offset'] + loc['virtual_size']:loc['raw_offset'] + end]):
        raise ValueError('Reserved UI slot padding is not empty')
    def offset(rva, size):
        matches = [s for s in sections if s['rva'] <= rva and rva + size <= s['rva'] + s['raw_size']]
        if len(matches) != 1:
            raise ValueError('RVA outside a unique file-backed section')
        s = matches[0]
        return s['raw_offset'] + rva - s['rva']
    updated = bytearray(data)
    for index, spec in enumerate(specs):
        encoded = 0xA0000001 | (spec['source_index'] << 1)
        if struct.unpack_from('<Q', data, offset(spec['old_slot_rva'], 8))[0] != encoded:
            raise ValueError('Unexpected original encoded literal slot')
        new_rva = loc['rva'] + start + index * 8
        struct.pack_into('<Q', updated, loc['raw_offset'] + start + index * 8,
                         0xA0000001 | ((first_index + index) << 1))
        for instruction, expected in spec['references']:
            at = offset(instruction, 7)
            if data[at:at + 7] != expected or len(expected) != 7:
                raise ValueError('Native UI instruction signature mismatch')
            old_target = instruction + 7 + struct.unpack_from('<i', expected, 3)[0]
            if old_target != spec['old_slot_rva']:
                raise ValueError('Native instruction targets the wrong literal')
            struct.pack_into('<i', updated, at + 3, new_rva - instruction - 7)
    struct.pack_into('<I', updated, loc['header'] + 8, end)
    return bytes(updated)


def patch_native_data(data):
    if hashlib.sha256(data).hexdigest() != NATIVE_BASE_HASH:
        raise ValueError('Unexpected native baseline for isolated UI strings')
    sections = pe_sections(data)
    updated = patch_lethal_tooltip(_patch_slots(data, UI_SLOTS, BASE_LITERAL_COUNT), sections)
    updated = patch_damage_type_display(updated, sections)
    return patch_reward_choice_display(updated, sections)


def patch_native_file(source, target):
    with target.open('xb') as handle:
        handle.write(patch_native_data(source.read_bytes()))
