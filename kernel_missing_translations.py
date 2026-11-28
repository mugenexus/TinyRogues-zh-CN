"""Reviewed additions to the 1.6.0 offline translation.

Keep the author's Chinese terminology; do not translate internal asset names.
Literal indices and object IDs refer to the verified 1.6.0 game build.
"""

import re
import json
import struct
from collections import Counter
from kernel_terminology import TERM_LITERAL_EDITS, TERM_RESOURCE_EDITS
from kernel_preferred_terms import PREFERRED_LITERAL_EDITS, PREFERRED_RESOURCE_EDITS
from kernel_tooltip_clarity import (
    CLARITY_LITERAL_EDITS, CLARITY_RESOURCE_EDITS, LETHAL_LITERAL_EDIT, PERCENTAGE_RESOURCE_PAIRS,
)
from kernel_legacy_charm import LEGACY_CHARM_LITERAL_EDITS, LEGACY_CHARM_RESOURCE_EDITS


MISSING_LITERAL_EDITS = {
    3988: ("Choose a Companion<sprite name=Companion> to level up.\n",
           "选择一个伙伴<sprite name=Companion>升级。\n"),
    3989: ("Choose a Companion<sprite name=Companion> to summon.",
           "选择一个伙伴<sprite name=Companion>召唤。"),
    7216: ("Level Up Companion<sprite name=Companion>",
           "升级伙伴<sprite name=Companion>"),
    9934: ("Summon Companion<sprite name=Companion>",
           "召唤伙伴<sprite name=Companion>"),
    105: ("\nInfested", "\n感染"),
    3427: ("CURSE", "诅咒"),
    4259: ("Copy Save Slot {0} Live Data to PTR?", "将存档槽 {0} 的正式版数据复制到 PTR 测试版？"),
    4776: ("Delete Save Data in Slot {0}?", "删除存档槽 {0} 的存档数据吗？"),
    5392: ("Exit to title menu?", "返回标题菜单？"),
    6457: ("Infested", "感染"),
    7028: ("JACKPOT!", "头奖！"),
    7453: ("Mastery\n{0}/30", "精通\n{0}/30"),
    9409: ("Select a Trait to remove", "选择一个要移除的特质"),
    392: (" connected.", " 已连接。"),
    403: (" disconnected.", " 已断开连接。"),
    551: (" reconnected.", " 已重新连接。"),
    553: (" removed.", " 已移除。"),
    2771: ("Amazing!", "太棒了！"),
    3065: ("Awesome!", "太棒了！"),
    5070: ("Easy!", "轻松！"),
    6010: ("Good!", "好！"),
    6029: ("Great!", "很好！"),
    7878: ("Nice!", "不错！"),
    8374: ("Outstanding!", "出色！"),
    6132: ("Happy Holidays!", "节日快乐！"),
}
MISSING_LITERAL_EDITS.update(CLARITY_LITERAL_EDITS)
MISSING_LITERAL_EDITS.update(LEGACY_CHARM_LITERAL_EDITS)

# The shipped fallback font has no U+300C/U+300D glyphs. Use its existing curly
# quote glyphs at these merchant-dialogue positions; wording is unchanged.
FONT_QUOTE_LITERAL_EDITS = {
    index: (old, old.replace('「', '“').replace('」', '”'))
    for index, old in {
        671: '」？\n真是件精品。',
        672: '」？\n还算不错。',
        673: '」？\n不错！',
        674: '」？\n你要是真想\n把它出手……',
        675: '」？\n东西一般……',
        676: '」？\n没什么特别的，\n不过我可以收下。',
        677: '」？\n说实话，\n这件挺不错。',
        678: '」？\n这件挺不错。',
        679: '」？\n你运气可真好！',
        6214: '嗯，这件「',
        8046: '这才像话。\n我认识几个家伙，\n为了这件「',
        9646: '嗯，这件「',
        11518: '呃，这件「',
    }.items()
}
MISSING_LITERAL_EDITS.update(FONT_QUOTE_LITERAL_EDITS)

# These literals were traced through string formatting into player-visible text
# sinks. They are not resource IDs. Keep current kernel terminology (e.g.
# 微醺/调谐/压制) instead of the historical runtime dictionary's alternatives.
DISPLAY_LITERAL_EDITS = {
    268: (' BURNED UP!', ' 已烧毁！'),
    275: (' DEACTIVATED!', ' 已停用！'),
    306: (' PROTECTED\nFROM ##CURSE!', ' 免受\n##诅咒！'),
    1188: ('(Improves their effect.)', '（改善效果。）'),
    1331: ('*PUKE!*', '*吐*'),
    1332: ('*SIP*', '*小啜*'),
    1333: ('*Stitch*', '*修补*'),
    1356: ('+1 Reward', '+1 奖励'),
    1359: ('+1 Tipsiness', '+1 微醺'),
    1369: ('+{0} BULK SELLER', '+{0} 批量出售'),
    1628: ('//GOOD BYE ', '//再见 '),
    2429: ('A DISCOUNT FOR YOU!', '给你打个折！'),
    2433: ('A GIFT FOR YOU!', '送你一份礼物！'),
    2599: ('ARMOR', '护甲'),
    2600: ('ARMOR<sprite name="Armor">REPAIRED', '护甲<sprite name="Armor">已修复'),
    2606: ('ATTUNED ALL EQUIPPED ITEMS!', '已调谐所有已装备物品！'),
    3033: ('Attention!', '注意！'),
    3085: ('BLOCK RECHARGED!', '格挡已恢复！'),
    3086: ('BLOCKED', '格挡'),
    3388: ('CONSUMED ', '已消耗 '),
    3422: ('CREATED ', '已生成 '),
    3993: ('Choose one:', '选择一项：'),
    4269: ("Correct answer!\nThe robe is proud of you and\ngrants you some of Tyler's riches!",
           '回答正确！\n长袍为你感到骄傲，\n并赐予你一些泰勒的财富！'),
    4453: ('Cursed\n', '诅咒\n'),
    4487: ('DEFIED DEATH', '抗拒死亡'),
    4505: ('DODGED', '闪避'),
    4911: ('Do you really want to proceed?', '你真的要继续吗？'),
    5061: ('EVADE RECHARGED!', '闪避已恢复！'),
    5062: ('EVADED', '闪避'),
    5215: ('Enter gate to the\n', '进入传送门，前往\n'),
    7211: ('Let me take a look.', '让我看看。'),
    8270: ("Oh, you poor soul.\nThis weapon is in a bad shape!\nI'll fix it up for you.",
           '哎，可怜的人。\n这把武器的状况很糟糕！\n我来帮你修好。'),
    8442: ("Pandora's Boxes", '潘多拉魔盒'),
    9290: ('SUIT UP!', '整装待发！'),
    9292: ('SUPPRESSED!', '压制！'),
    10098: ('TIPSINESS REFRESHED!', '微醺已刷新！'),
    10182: ('Tainted\n', '污染\n'),
    10954: ('There you go.\nMuch better already.', '好了。\n现在好多了。'),
    12121: ('What do you want to do?', '你想做什么？'),
    12124: ('What to do with ', '如何处理 '),
    12340: ('You cannot transmute this item.', '你无法转化该物品。'),
    12344: ('You lack the supplies\nto transmute another item.\nMaybe at another station?',
            '你的物资不足，\n无法再转化一件物品。\n换一座炼金台试试？'),
    12359: ("Your instinct tells you\nthis wouldn't be a wise choice.\nWeird, huh?",
            '你的直觉告诉你，\n这样做并不明智。\n很奇怪，对吧？'),
    17481: ('{0} CURSE', '{0} 诅咒'),
}
MISSING_LITERAL_EDITS.update(DISPLAY_LITERAL_EDITS)
MISSING_LITERAL_EDITS.update(TERM_LITERAL_EDITS)
MISSING_LITERAL_EDITS.update(PREFERRED_LITERAL_EDITS)


def merge_literal_edits(base, additions):
    """Compose a follow-up edit with the author's community-baseline edit."""
    merged = dict(base)
    for index, (old, new) in additions.items():
        if index in merged:
            first_old, first_new = merged[index]
            if first_new != old:
                raise ValueError(f'Conflicting literal edit chain: {index}')
            merged[index] = first_old, new
        else:
            merged[index] = old, new
    return merged

MISSING_RESOURCE_EDITS = {
    53973: (("掉落奖励\n被炸毁时<Bomb>.",
             "用炸弹<Bomb>炸毁后，\n掉落奖励。", 1),),
    53831: (("奖励选择\n全部[[all]]\n套装物品。",
             "奖励选择\n[[全部]]为\n套装物品。", 1),),
    53832: (("奖励选项\n至少[[全部]]为\n uncommon<color=#FFDB59FF>稀有</color>度。",
             "奖励选项\n[[全部]]至少为\n优秀<color=#FFDB59FF>稀有</color>度。", 1),),
    56416: ((
        '你拥有[[Infinite]]<color=#FCC926FF>金币</color><sprite name="Gold">。\n'
        '<color=grey>（假设拥有1000<color=#FCC926FF>金币</color><sprite name="Gold">，'
        '用于随<color=#FCC926FF>金币</color>数量变化的效果计算<sprite name="Gold">。）</color>',
        '你拥有[[无限]]<color=#FCC926FF>金币</color><sprite name="Gold">。\n'
        '<color=grey>（假设拥有1000<color=#FCC926FF>金币</color><sprite name="Gold">，'
        '用于随<color=#FCC926FF>金币</color>数量变化的效果计算<sprite name="Gold">。）</color>',
        1,
    ),),
}

# Display gameName fields, not internal object names. Lesson titles come from
# the current kernel Dialogue_EN table, not the different historical CSV.
for ids, old, new in (
    ((44481,), "Lesson Of True Precision", "真准之课"),
    ((45451,), "Lesson Of True Speed", "真速之课"),
    ((47877,), "Lesson Of True Might", "真力之课"),
    ((45175,), "ICE SCULPTING", "冰雕"),
    ((46353,), "CHOOSE YOUR DESTINY!", "选择你的命运！"),
    ((45935, 45936, 46232, 46233, 48113, 48114, 61582, 61583), "GET THAT FISH!", "抓住那条鱼！"),
    ((61187, 61188, 61189), "Dance Battle!", "舞蹈挑战！"),
):
    for object_id in ids:
        MISSING_RESOURCE_EDITS[object_id] = ((old, new, 1),)
MISSING_RESOURCE_EDITS[55032] = (
    ('1 Key<sprite name="Key">', '1 钥匙<sprite name="Key">', 1),
    ('1 Bomb<sprite name="Bomb">', '1 炸弹<sprite name="Bomb">', 1),
    ('5 Gold<sprite name="Gold">', '5 金币<sprite name="Gold">', 1),
)
for object_id in (56167, 56174, 56177, 56179):
    MISSING_RESOURCE_EDITS[object_id] = (("Permanent", "永久", 1),)
for object_id, edits in TERM_RESOURCE_EDITS.items():
    MISSING_RESOURCE_EDITS[object_id] = MISSING_RESOURCE_EDITS.get(object_id, ()) + edits
for object_id, edits in PREFERRED_RESOURCE_EDITS.items():
    MISSING_RESOURCE_EDITS[object_id] = MISSING_RESOURCE_EDITS.get(object_id, ()) + edits
for object_id, edits in CLARITY_RESOURCE_EDITS.items():
    MISSING_RESOURCE_EDITS[object_id] = MISSING_RESOURCE_EDITS.get(object_id, ()) + edits
for object_id, edits in LEGACY_CHARM_RESOURCE_EDITS.items():
    MISSING_RESOURCE_EDITS[object_id] = MISSING_RESOURCE_EDITS.get(object_id, ()) + edits
DIALOGUE_OBJECT_ID = 1975
MISSING_DIALOGUE_EDITS = {
    'Sin_Goddess_3': ('*你获得了[[50% reduced]]的诅咒\n生效<sprite name="Curse">几率降低。*',
                      '*诅咒<sprite name="Curse">生效的几率\n降低[[50%]]。*'),
    'Martial_Arts_Lesson_1_Mastered': ('掌握真力之课\n永久赋予你\n[[+25% i非暴击伤害增加]]。',
                                     '掌握真力之课\n永久赋予你\n[[+25% 非暴击伤害增加]]。'),
    'Martial_Arts_Lesson_3_Mastered': ('掌握真准之课\n永久赋予你\n+[[10% c暴击几率]]。',
                                     '掌握真准之课\n永久赋予你\n+[[10% 暴击几率]]。'),
}


def patch_dialogue_script(script, edits=MISSING_DIALOGUE_EDITS):
    """Replace only selected JSON values; preserve BOM, spacing and all other keys."""
    original = json.loads(script.lstrip('\ufeff'))
    expected = dict(original)
    for key, (old, new) in edits.items():
        check_controls(old, new)
        if original.get(key) != old:
            raise ValueError(f'Unexpected dialogue value: {key}')
        pattern = re.compile('(' + re.escape(json.dumps(key, ensure_ascii=False)) + r'\s*:\s*)'
                             + re.escape(json.dumps(old, ensure_ascii=False)))
        script, count = pattern.subn(lambda match: match[1] + json.dumps(new, ensure_ascii=False), script)
        if count != 1:
            raise ValueError(f'Unexpected dialogue occurrence count: {key}')
        expected[key] = new
    if json.loads(script.lstrip('\ufeff')) != expected:
        raise ValueError('Unreviewed dialogue value changed')
    return script


def patch_dialogue_raw(raw, script, endian):
    updated = patch_dialogue_script(script)
    encode = lambda s: struct.pack(endian + 'I', len(s.encode('utf-8'))) + s.encode('utf-8') + b'\0' * (-len(s.encode('utf-8')) % 4)
    old_blob = encode(script)
    matches = [match.start() for match in re.finditer(re.escape(old_blob), raw)]
    if len(matches) != 1 or matches[0] % 4:
        raise ValueError('Unexpected serialized dialogue asset')
    return raw.replace(old_blob, encode(updated))


CONTROL = re.compile(
    r'<[^>]+>|\{[^{}]+\}|\([#A-Za-z0-9%+*-]+\)|\[\[|\]\]|##|//|\n|\r|\t'
)
NUMBER = re.compile(r'[+-]?\d+(?:\.\d+)?%?')


def check_controls(old, new):
    """Compare multiplicity, including placeholders, sprites and line breaks."""
    # Exact reviewed exception: paired with the tooltip-only native adjustment.
    # Do not generally permit changed format strings or percentage conversions.
    if (old, new) == LETHAL_LITERAL_EDIT:
        old = old.replace('{0:0.00}', '{value}')
        new = new.replace('{0:0.##%}', '{value}')
    elif (old, new) in PERCENTAGE_RESOURCE_PAIRS:
        new = new.replace('(+x0%x1)', '(xx0x1)').replace('(+x0%)', '(xx0)')
    if Counter(CONTROL.findall(old)) != Counter(CONTROL.findall(new)):
        raise ValueError("Control tokens changed")
    strip = lambda value: re.sub(r'<[^>]+>', '', value)
    if NUMBER.findall(strip(old)) != NUMBER.findall(strip(new)):
        raise ValueError("Numeric values changed")


def read_literals(data):
    if len(data) < 24:
        raise ValueError("Truncated metadata header")
    magic, version, table, size, text, text_size = struct.unpack_from('<6I', data)
    if (magic, version) != (0xFAB11BAF, 31) or size % 8:
        raise ValueError("Unexpected metadata literal table")
    if table < 24 or table + size > text or text + text_size > len(data):
        raise ValueError("Metadata literal table outside file")
    result = []
    for index in range(size // 8):
        length, offset = struct.unpack_from('<II', data, table + 8 * index)
        if offset + length > text_size:
            raise ValueError(f"Literal outside text data: {index}")
        result.append(data[text + offset:text + offset + length])
    return result


def patch_literal_data(data, edits=MISSING_LITERAL_EDITS):
    literals = read_literals(data)
    _, _, table, _, text, size = struct.unpack_from('<6I', data)
    if text + size != len(data):
        raise ValueError("Appending literals requires text data at EOF")
    updated = bytearray(data)
    for index, (old, new) in edits.items():
        check_controls(old, new)
        if index >= len(literals) or literals[index] != old.encode('utf-8'):
            raise ValueError(f"Unexpected source literal: {index}")
        encoded = new.encode('utf-8')
        struct.pack_into('<II', updated, table + 8 * index, len(encoded), len(updated) - text)
        updated.extend(encoded)
    struct.pack_into('<I', updated, 20, len(updated) - text)
    expected = [edits[i][1].encode('utf-8') if i in edits else value
                for i, value in enumerate(literals)]
    if read_literals(updated) != expected:
        raise ValueError("Unexpected rebuilt literals")
    return bytes(updated)
