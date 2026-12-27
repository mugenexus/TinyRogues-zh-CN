"""Build a standalone Alpha language file; never overwrite the source."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

TOKEN = re.compile(r'\{[^{}]*\}|\[[^\]]*\]|<[^>]*>')
FORMS = {'singular', 'plural', 'Singular', 'Plural', 'default', 'one', 'other',
         'knife', 'halberd', 'gardenFork', 'smgs', 'tag'}


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate language key')
    return result


def community_r2(source, archive):
    # Only the reviewed pair: the community file has no English source for comparison.
    if hashlib.sha256(source.read_bytes()).hexdigest() != 'a84b964a2fea9d4c8b46a4a44cc28a405e7947be52f1c4d882d4fc851ac8167f':
        raise ValueError('R2 merge requires the reviewed Alpha 27520478 source')
    with zipfile.ZipFile(archive) as z:
        payload = z.read('手动安装/ChineseSimplified.json')
    if hashlib.sha256(payload).hexdigest() != 'b6c351541d33befc1ff866bde693c8dc04b5c6a55a191118daa4b0ec123c0266':
        raise ValueError('Unreviewed community language file')
    return json.loads(payload.decode('utf-8-sig'), object_pairs_hook=unique)


def build(source, output, community=None):
    extra = community_r2(source, community) if community else {}
    raw = source.read_text(encoding='utf-8-sig')
    data = json.loads(re.sub(r'(?m)^[ \t]*//.*$', '', raw), object_pairs_hook=unique)
    if data['Language'] != 'English':
        raise ValueError('Expected English source')
    data.update(Language='简体中文', Culture='zh-CN', PluralLocale='zh')
    memory = defaultdict(set)
    root = Path(__file__).parent
    legacy = root / 'translations_zh.csv'
    if legacy.exists():
        with legacy.open(encoding='utf-8-sig', newline='') as f:
            for row in csv.DictReader(f):
                en, zh = (row[k].replace('\\n', '\n') for k in ('source_text', 'translation_zh'))
                if re.search('[一-龥]', zh) and TOKEN.findall(en) == TOKEN.findall(zh):
                    memory[en].add(zh)
    rules = json.loads((root / 'alpha_zh.json').read_text(encoding='utf8'), object_pairs_hook=unique)
    pending, used = [], set()
    count = 0
    imported = 0
    for section, entries in data.items():
        if not isinstance(entries, dict):
            continue
        for key, value in entries.items():
            forms = isinstance(value, dict)
            for form, en in (value.items() if forms else [(None, value)]):
                if forms and form not in FORMS:
                    continue
                if not isinstance(en, str):
                    raise ValueError((section, key, form))
                zh = rules.get(section, {}).get(en)
                # Identical English strings can name different skills and effects.
                if isinstance(zh, dict):
                    zh = zh[key]
                if zh is None and extra and en not in ('readme.txt', 'reset.exe'):
                    candidate = extra.get(section, {}).get(key)
                    if forms:
                        candidate = candidate.get(form) if isinstance(candidate, dict) else None
                    if isinstance(candidate, str) and re.search('[一-龥]', candidate):
                        # Chinese may reorder named references and indexed arguments.
                        if (Counter(TOKEN.findall(en)) != Counter(TOKEN.findall(candidate))
                                or re.findall('<[^>]*>', en) != re.findall('<[^>]*>', candidate)
                                or Counter(re.findall(r'\([A-Z][a-zA-Z]+\)', en)) != Counter(re.findall(r'\([A-Z][a-zA-Z]+\)', candidate))):
                            raise ValueError((section, key, en, candidate))
                        zh = candidate
                        imported += 1
                elif zh is not None:
                    expected = Counter(TOKEN.findall(en))
                    # Only these descriptions repeat the name as the subject of the second sentence.
                    if (section == 'EffectDescriptions' and expected['{0}'] == 1
                            and (key in ('GainCompanion', 'GainCompanionWithCurrentInfo')
                                 or key.endswith('GrantOrbital'))
                            and zh.count('「{0}」') == 2):
                        expected['{0}'] += 1
                    if (expected != Counter(TOKEN.findall(zh))
                            or re.findall('<[^>]*>', en) != re.findall('<[^>]*>', zh)
                            or not zh.strip()):
                        raise ValueError((section, key, en, zh))
                    used.add((section, en))
                if zh is None:
                    pending.append((section, key, form, en, ' | '.join(sorted(memory.get(en, ())))))
                    continue
                if forms:
                    value[form] = zh
                else:
                    entries[key] = zh
                count += 1
    unused = {(sec, en) for sec, group in rules.items() for en in group} - used
    if unused:
        raise ValueError(f'Source changed or stale rules: {unused}')
    output.mkdir(parents=True, exist_ok=False)
    with (output / 'review.csv').open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['section', 'key', 'form', 'source', 'candidate'])
        writer.writerows(pending)
    (output / 'ChineseSimplified.json').write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')
    print(f'Translated {count} (R2: {imported}); pending {len(pending)}; CSV candidates {sum(bool(r[-1]) for r in pending)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--community-r2', type=Path, help='Optional local R2 ZIP, Alpha 27520478 only')
    args = parser.parse_args()
    build(args.source, args.output, args.community_r2)
