"""Localize the equipment category used by the shrine's random reward UI.

Use the community patch's existing EquipmentType formatter. Its unknown-value
branch calls the original SplitByUpperCase function, preserving the fallback.
"""
import hashlib
import struct
from kernel_damage_type_display import _offset

CHOICE_CALL_RVA = 0x41849C
CHOICE_CALL_SOURCE = bytes.fromhex('e8afa00800')
EQUIPMENT_MAPPER_RVA = 0x31B2050
EQUIPMENT_MAPPER_SIZE = 0xC4
EQUIPMENT_MAPPER_SHA256 = '93b3d183ec6a30e1f36f185848e38aecea08c5e1f2b6717308fd1f34273ca090'


def _patch_choice_call(data, sections):
    at = _offset(sections, CHOICE_CALL_RVA, 5)
    if data[at:at + 5] != CHOICE_CALL_SOURCE:
        raise ValueError('Unexpected equipment reward display call')
    replacement = b'\xe8' + struct.pack('<i', EQUIPMENT_MAPPER_RVA - CHOICE_CALL_RVA - 5)
    return data[:at] + replacement + data[at + 5:]


def patch_reward_choice_display(data, sections):
    at = _offset(sections, EQUIPMENT_MAPPER_RVA, EQUIPMENT_MAPPER_SIZE)
    if hashlib.sha256(data[at:at + EQUIPMENT_MAPPER_SIZE]).hexdigest() != EQUIPMENT_MAPPER_SHA256:
        raise ValueError('Unexpected community equipment-type UI mapper')
    return _patch_choice_call(data, sections)
