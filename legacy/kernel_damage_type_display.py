"""Reuse the community patch's damage-type names for infusion descriptions.

DamageInfusionEffect boxes its DamageType as format argument 3. Enum formatting
bypasses the existing UI mapper, leaving e.g. Nature visible in Chinese text.
Convert that boxed value with the existing mapper before storing the argument.
The destination is object[]; its element accepts the resulting System.String.
This replaces a redundant cast to System.Object, not a damage calculation.
"""
import hashlib
import struct

DISPLAY_RVA = 0x537CB7
DISPLAY_SOURCE = bytes.fromhex('488b16488bc8488b5240e8ca47d2ff')
MAPPER_RVA = 0x31B21C0
MAPPER_SIZE = 0x1AA
MAPPER_SHA256 = '22c8d00929cbb88e3179a9764d0c37929d9ff06c8219fcb4958c77a9ae02a6c7'


def _offset(sections, rva, size):
    found = [s for s in sections if s['rva'] <= rva
             and rva + size <= s['rva'] + s['raw_size'] and s['flags'] & 0x20000000]
    if len(found) != 1:
        raise ValueError('Damage display patch outside a unique executable section')
    section = found[0]
    return section['raw_offset'] + rva - section['rva']


def _patch_display_argument(data, sections):
    at = _offset(sections, DISPLAY_RVA, len(DISPLAY_SOURCE))
    if data[at:at + len(DISPLAY_SOURCE)] != DISPLAY_SOURCE:
        raise ValueError('Unexpected damage infusion display instructions')
    # mov rcx,rbp; xor edx,edx; call existing boxed-enum UI mapper;
    # mov rbp,rax; nop; nop. The original non-null check/store follows.
    replacement = (bytes.fromhex('4889e931d2e8')
                   + struct.pack('<i', MAPPER_RVA - (DISPLAY_RVA + 10))
                   + bytes.fromhex('4889c59090'))
    return data[:at] + replacement + data[at + len(DISPLAY_SOURCE):]


def patch_damage_type_display(data, sections):
    at = _offset(sections, MAPPER_RVA, MAPPER_SIZE)
    if hashlib.sha256(data[at:at + MAPPER_SIZE]).hexdigest() != MAPPER_SHA256:
        raise ValueError('Unexpected community damage-type UI mapper')
    return _patch_display_argument(data, sections)
