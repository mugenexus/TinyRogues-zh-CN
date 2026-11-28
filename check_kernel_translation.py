"""Verify reviewed omission fixes without launching or modifying a Steam install.

Reports are local: they can contain extracted game text and should not be committed.
English detection is a review aid, not a claim that every English string is visible.
"""

import argparse
import csv
import hashlib
import json
import re
import shutil
import struct
from collections import Counter
from pathlib import Path

from kernel_missing_translations import (
    MISSING_LITERAL_EDITS, MISSING_RESOURCE_EDITS, check_controls,
    patch_literal_data, read_literals, MISSING_DIALOGUE_EDITS, DIALOGUE_OBJECT_ID, patch_dialogue_raw,
    FONT_QUOTE_LITERAL_EDITS,
)
from kernel_localized_slots import append_ui_literals, patch_native_data, patch_native_file, UI_SLOTS
from kernel_font_alignment import FONT_RESOURCE, FONT_OBJECTS, patch_font_resource, verify_font_resource
from kernel_terminology import TERM_ASSET_EDITS, TERM_FIELD_COUNT, patch_term_asset, verify_term_asset
from kernel_preferred_terms import PREFERRED_FIELD_COUNT

RESOURCE = Path('Tiny Rogues_Data/resources.assets')
METADATA = Path('Tiny Rogues_Data/il2cpp_data/Metadata/global-metadata.dat')
NATIVE = Path('GameAssembly.dll')


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def safe_path(root, relative):
    if not relative or '\\' in relative or ':' in relative:
        raise ValueError(f'Unsafe manifest path: {relative}')
    part = Path(relative)
    root = root.resolve()
    target = (root / part).resolve()
    if part.is_absolute() or '..' in part.parts or not target.is_relative_to(root) or target == root:
        raise ValueError(f'Unsafe manifest path: {relative}')
    return target


def validate_reference(reference, manifest):
    if manifest.get('architecture') != 'offline-resources':
        raise ValueError('Expected an offline reference release')
    targets = {row['file']: row['after'] for row in manifest['files']}
    if not targets.keys() <= manifest['baseline'].keys():
        raise ValueError('Patch files outside baseline')
    for name, before in manifest['baseline'].items():
        path = safe_path(reference, name)
        expected = targets.get(name, before)
        if digest(path) != expected['sha256']:
            raise ValueError(f'Reference release hash mismatch: {name}')


def prepare_preview(reference, output, manifest):
    """Copy manifest-listed files only, then apply the reviewed changes."""
    reference, output = reference.resolve(), output.resolve()
    if output.exists() or output.is_relative_to(reference) or reference.is_relative_to(output):
        raise ValueError('Preview must be a new directory outside the reference')
    validate_reference(reference, manifest)
    output.mkdir(parents=True)
    for name in manifest['baseline']:
        if Path(name) in {RESOURCE, METADATA, NATIVE, FONT_RESOURCE, *TERM_ASSET_EDITS}:
            continue
        target = safe_path(output, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(safe_path(reference, name), target)
    from build_kernel_preview import patch_resources
    (output / RESOURCE).parent.mkdir(parents=True, exist_ok=True)
    patch_resources(reference / RESOURCE, output / RESOURCE, MISSING_RESOURCE_EDITS)
    patch_native_file(reference / NATIVE, output / NATIVE)
    patch_font_resource(reference / FONT_RESOURCE, output / FONT_RESOURCE)
    for relative, edits in TERM_ASSET_EDITS.items():
        patch_term_asset(reference / relative, output / relative, edits)
    target = output / METADATA
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as handle:
        handle.write(append_ui_literals(patch_literal_data((reference / METADATA).read_bytes())))


def serialized_strings(raw, endian):
    """Inspect aligned UTF-8 string candidates, without altering serialization.

    IL2CPP assets lack complete type trees here. This is deliberately heuristic;
    candidate strings may include internal fields and are never auto-translated.
    """
    offset = 0
    while offset + 4 <= len(raw):
        length = struct.unpack_from(endian + 'i', raw, offset)[0]
        if 2 <= length <= 100000 and offset + 4 + length <= len(raw):
            try:
                value = raw[offset + 4:offset + 4 + length].decode('utf-8')
            except UnicodeDecodeError:
                value = ''
            if value and all(c.isprintable() or c in '\n\r\t' for c in value):
                yield offset, value
                offset += 4 + (length + 3) // 4 * 4
                continue
        offset += 4


def visible_words(value):
    value = re.sub(r'<[^>]+>|\{[^{}]+\}|\([#A-Za-z0-9%+*-]+\)', '', value)
    return re.findall(r'[A-Za-z][A-Za-z\x27-]{2,}', value)


def residual_reason(value):
    words = visible_words(value)
    allowed = {'Boss', 'EXP', 'STR', 'DEX', 'INT', 'DPS', 'FPS', 'Steam', 'Discord', 'NaN'}
    if not any(word not in allowed for word in words):
        return None
    if re.search(r'[\u3400-\u9fff]', value):
        return 'mixed_text_review'
    if re.search(r'\s', value) and not re.search(r'Assembly|Exception|UnityEngine|https?://', value):
        return 'english_text_review'
    return 'english_word_review'


def verify(reference, candidate, manifest):
    """Fail on any change outside the reviewed fields."""
    validate_reference(reference, manifest)
    if candidate.resolve() == reference.resolve():
        raise ValueError('Candidate and reference must differ')
    for name in manifest['baseline']:
        if Path(name) not in {RESOURCE, METADATA, NATIVE, FONT_RESOURCE, *TERM_ASSET_EDITS}:
            if digest(safe_path(reference, name)) != digest(safe_path(candidate, name)):
                raise ValueError(f'Unrelated file changed: {name}')
    before_data = (reference / METADATA).read_bytes()
    expected_data = append_ui_literals(patch_literal_data(before_data))
    actual_data = (candidate / METADATA).read_bytes()
    if actual_data != expected_data:
        raise ValueError('Metadata differs from the exact reviewed patch')
    if (candidate / NATIVE).read_bytes() != patch_native_data((reference / NATIVE).read_bytes()):
        raise ValueError('Native display changes differ from the exact reviewed patch')
    font_objects_checked = verify_font_resource(reference / FONT_RESOURCE, candidate / FONT_RESOURCE)
    term_objects_checked = sum(verify_term_asset(reference / rel, candidate / rel, edits)
                               for rel, edits in TERM_ASSET_EDITS.items())
    other_term_fields = sum(n for objs in TERM_ASSET_EDITS.values() for edits in objs.values() for _, _, n in edits)
    before_literals, after_literals = read_literals(before_data), read_literals(actual_data)
    for index, (old, new) in MISSING_LITERAL_EDITS.items():
        check_controls(old, new)
        if before_literals[index].decode('utf-8') != old or after_literals[index].decode('utf-8') != new:
            raise ValueError(f'Literal verification failed: {index}')

    import UnityPy
    original_env = UnityPy.load(str(reference / RESOURCE))
    updated_env = UnityPy.load(str(candidate / RESOURCE))
    original = {obj.path_id: obj for obj in original_env.objects}
    updated = {obj.path_id: obj for obj in updated_env.objects}
    if original.keys() != updated.keys():
        raise ValueError('Resource object IDs changed')
    for object_id, obj in original.items():
        raw = obj.get_raw_data()
        if object_id == DIALOGUE_OBJECT_ID:
            raw = patch_dialogue_raw(raw, obj.read().m_Script, obj.reader.endian)
        for old, new, count in MISSING_RESOURCE_EDITS.get(object_id, ()):
            check_controls(old, new)
            encode = lambda s: struct.pack(obj.reader.endian + 'I', len(s.encode('utf-8'))) + s.encode('utf-8') + b'\0' * (-len(s.encode('utf-8')) % 4)
            source = encode(old)
            offsets = [match.start() for match in re.finditer(re.escape(source), raw)]
            if len(offsets) != count or any(offset % 4 for offset in offsets):
                raise ValueError(f'Unexpected serialized source: {object_id}')
            raw = raw.replace(source, encode(new))
        if updated[object_id].type != obj.type or updated[object_id].get_raw_data() != raw:
            raise ValueError(f'Unreviewed resource change: {object_id}')
    summary = {
        'status': 'passed', 'manifest_files_checked': len(manifest['baseline']),
        'metadata_literals_checked': len(after_literals),
        'resource_objects_checked': len(original),
        'font_resource_objects_checked': font_objects_checked,
        'numeric_font_assets_adjusted': len(FONT_OBJECTS),
        'terminology_asset_objects_checked': term_objects_checked,
        'terminology_fields_updated': TERM_FIELD_COUNT,
        'preferred_name_fields_updated': PREFERRED_FIELD_COUNT,
        'fixed_literals': len(MISSING_LITERAL_EDITS),
        'fixed_resource_fields': sum(count for rows in MISSING_RESOURCE_EDITS.values() for _, _, count in rows),
        'fixed_dialogue_values': len(MISSING_DIALOGUE_EDITS),
        'font_quote_compatibility_fixes': len(FONT_QUOTE_LITERAL_EDITS),
        'isolated_ui_literals': len(UI_SLOTS),
        'fixed_translation_fields': len(MISSING_LITERAL_EDITS) - len(FONT_QUOTE_LITERAL_EDITS)
            + sum(count for rows in MISSING_RESOURCE_EDITS.values() for _, _, count in rows)
            + len(MISSING_DIALOGUE_EDITS) + len(UI_SLOTS) + other_term_fields,
        'dialogue_entries_checked': len(json.loads(updated[DIALOGUE_OBJECT_ID].read().m_Script.lstrip('\ufeff'))),
        'game_launched': False,
        'limits': 'Exact patch integrity verified; English candidates are heuristic. Layout and live code paths require playtesting.',
    }
    return summary


def residual_inventory(candidate):
    rows = []
    literals = read_literals((candidate / METADATA).read_bytes())
    for index, value in enumerate(literals):
        text = value.decode('utf-8', errors='replace')
        reason = residual_reason(text)
        if reason:
            rows.append({'container': METADATA.as_posix(), 'location': f'literal:{index}',
                         'context': '', 'reason': reason, 'text': text})
    import UnityPy
    object_count = string_count = 0
    # Enumerate all asset containers in the copied game, including scene files.
    data_root = candidate / 'Tiny Rogues_Data'
    for path in sorted(data_root.rglob('*')):
        if not path.is_file() or not (path.suffix == '.assets' or re.fullmatch(r'level\d+', path.name)):
            continue
        env = UnityPy.load(str(path))
        object_count += len(env.objects)
        for obj in env.objects:
            if obj.type.name == 'TextAsset' and obj.read().m_Name == 'Dialogue_EN':
                for key, text in json.loads(obj.read().m_Script.lstrip('\ufeff')).items():
                    reason = residual_reason(text)
                    if reason:
                        rows.append({'container': path.relative_to(candidate).as_posix(),
                                     'location': f'object:{obj.path_id}:key:{key}',
                                     'context': 'Dialogue_EN', 'reason': reason, 'text': text})
            if obj.type.name != 'MonoBehaviour':
                continue
            fields = list(serialized_strings(obj.get_raw_data(), obj.reader.endian))
            string_count += len(fields)
            context = fields[0][1] if fields else ''
            for offset, text in fields[1:]:  # m_Name is an internal object name.
                reason = residual_reason(text)
                if reason:
                    rows.append({'container': path.relative_to(candidate).as_posix(),
                                 'location': f'object:{obj.path_id}:offset:{offset}',
                                 'context': context, 'reason': reason, 'text': text})
    return rows, {'inventory_asset_objects': object_count,
                  'inventory_serialized_string_candidates': string_count}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare-preview', type=Path, help='Create a new corrected copy; never use the Steam install')
    group.add_argument('--candidate', type=Path)
    parser.add_argument('--report-dir', required=True, type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    if args.prepare_preview:
        prepare_preview(args.reference, args.prepare_preview, manifest)
    candidate = args.candidate or args.prepare_preview
    report_root = args.report_dir.resolve()
    if report_root.is_relative_to(args.reference.resolve()) or report_root.is_relative_to(candidate.resolve()):
        raise ValueError('Reports must be outside the reference and candidate game copies')
    # Clear a previous successful status before verification, so a failed rerun
    # cannot leave a stale success report behind.
    report_root.mkdir(parents=True, exist_ok=True)
    (report_root / 'summary.json').write_text('{"status": "running"}\n', encoding='utf-8')
    summary = verify(args.reference, candidate, manifest)
    rows, counts = residual_inventory(candidate)
    summary.update(counts)
    summary['residual_review_candidates'] = len(rows)
    summary['candidate_categories'] = dict(Counter(row['reason'] for row in rows))
    fixes = [
        {'container': METADATA.as_posix(), 'location': f'literal:{index}', 'before': old, 'after': new}
        for index, (old, new) in MISSING_LITERAL_EDITS.items()
    ] + [
        {'container': RESOURCE.as_posix(), 'location': f'object:{object_id}', 'before': old, 'after': new}
        for object_id, edits in MISSING_RESOURCE_EDITS.items() for old, new, _ in edits
    ] + [
        {'container': RESOURCE.as_posix(), 'location': f'object:{DIALOGUE_OBJECT_ID}:key:{key}', 'before': old, 'after': new}
        for key, (old, new) in MISSING_DIALOGUE_EDITS.items()
    ] + [
        {'container': NATIVE.as_posix(), 'location': f'isolated_ui_literal:{s["source_index"]}',
         'before': s['source'], 'after': s['translation']}
        for s in UI_SLOTS
    ] + [
        {'container': rel.as_posix(), 'location': f'object:{oid}', 'before': old, 'after': new}
        for rel, objects in TERM_ASSET_EDITS.items() for oid, edits in objects.items() for old, new, _ in edits
    ]
    with (report_root / 'reviewed_fixes.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['container', 'location', 'before', 'after'])
        writer.writeheader()
        writer.writerows(fixes)
    with (report_root / 'residual_candidates.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['container', 'location', 'context', 'reason', 'text'])
        writer.writeheader()
        writer.writerows(rows)
    (report_root / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
