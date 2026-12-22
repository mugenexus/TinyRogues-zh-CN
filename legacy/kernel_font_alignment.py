"""Raise menu numeric glyphs to align with the existing Chinese fallback font.

Offsets are HorizontalBearingY fields traced from the verified TMP glyph table.
Keep glyph shapes, size, advance, font face metrics and atlas textures unchanged.
"""
import hashlib
import struct
from pathlib import Path

FONT_RESOURCE = Path('Tiny Rogues_Data/sharedassets0.assets')
FONT_OBJECTS = {
    304: ('505fd95fb0bf1353173dd14c81f074d081186cf1490eda463f6aa9f5889623bf',
          ((624, 20), (780, 24), (832, 24), (936, 20), (988, 4), (1040, 12),
           (1092, 4), (1144, 24), (1196, 24), (1248, 24), (1300, 24), (1352, 24),
           (1404, 24), (1456, 24), (1508, 24), (1560, 24), (1612, 24), (1664, 24), (1872, 16))),
    308: ('56b0e0b0ee2b66b27487bf90a9d588387af10acd89197e3d941abd733c0f1ed3',
          ((520, 20), (676, 24), (728, 24), (832, 20), (884, 4), (936, 12),
           (988, 4), (1040, 24), (1092, 24), (1144, 24), (1196, 24), (1248, 24),
           (1300, 24), (1352, 24), (1404, 24), (1456, 24), (1508, 24), (1560, 24), (1768, 16))),
}
NUMERIC_CHARACTERS = '0123456789+-.,/%=()'
BEARING_SHIFT = 8.0  # 0.25 em in the 32-point menu fonts; leaves size unchanged.
# The multiplier is ASCII x, not U+00D7. Its glyph is 20 units high versus
# the digits' 28. Move its center to the shifted numeric center (18 units).
MULTIPLIER_FIELDS = {304: (4940, 16.0), 308: (4836, 16.0)}
MULTIPLIER_SHIFT = 12.0


def patch_font_raw(raw, object_id, endian='<'):
    expected, fields = FONT_OBJECTS[object_id]
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected numeric font baseline: {object_id}')
    updated = bytearray(raw)
    for offset, before in fields:
        if offset + 4 > len(raw) or struct.unpack_from(endian + 'f', raw, offset)[0] != before:
            raise ValueError(f'Unexpected glyph metric: {object_id}:{offset}')
        struct.pack_into(endian + 'f', updated, offset, before + BEARING_SHIFT)
    offset, before = MULTIPLIER_FIELDS[object_id]
    if offset + 4 > len(raw) or struct.unpack_from(endian + 'f', raw, offset)[0] != before:
        raise ValueError(f'Unexpected multiplier glyph metric: {object_id}:{offset}')
    struct.pack_into(endian + 'f', updated, offset, before + MULTIPLIER_SHIFT)
    return bytes(updated)


def verify_font_resource(source, candidate):
    import UnityPy
    original = {o.path_id: o for o in UnityPy.load(str(source)).objects}
    updated = {o.path_id: o for o in UnityPy.load(str(candidate)).objects}
    if original.keys() != updated.keys() or not FONT_OBJECTS.keys() <= original.keys():
        raise ValueError('Numeric font resource object IDs changed')
    for oid, obj in original.items():
        raw = obj.get_raw_data()
        expected = patch_font_raw(raw, oid, obj.reader.endian) if oid in FONT_OBJECTS else raw
        if obj.type != updated[oid].type or updated[oid].get_raw_data() != expected:
            raise ValueError(f'Unreviewed numeric font resource change: {oid}')
    return len(original)


def patch_font_resource(source, target):
    import UnityPy
    env = UnityPy.load(str(source))
    objects = {o.path_id: o for o in env.objects}
    if not FONT_OBJECTS.keys() <= objects.keys():
        raise ValueError('Numeric font objects are missing')
    for oid in FONT_OBJECTS:
        obj = objects[oid]
        obj.set_raw_data(patch_font_raw(obj.get_raw_data(), oid, obj.reader.endian))
    with target.open('xb') as handle:
        handle.write(env.file.save())
    verify_font_resource(source, target)
