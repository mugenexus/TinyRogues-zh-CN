"""Clarifications checked against this build's serialized data and native code.

Lethal damage is linear in the target's missing health fraction. Its tooltip
alone adds 1 to the per-percent bonus before formatting; skip that addition so
the original dynamic coefficient can be shown as a percentage. Combat code is
not patched. Weapon names use a separate literal slot for the bonus component.
"""

LETHAL_LITERAL_EDIT = (
    '致命一击<Lethal>造成\n[[x{0:0.00}]]伤害 / 每1%<color=#FF3326FF>生命</color><Heart>\n'
    '（按目标已损失<color=#FF3326FF>生命</color>计算）。',
    '目标每损失1%<color=#FF3326FF>生命</color><Heart>，\n'
    '致命一击<Lethal>伤害提高[[{0:0.##%}]]。\n'
    '（以目标<color=#FF3326FF>生命</color>上限为基准）',
)
CLARITY_LITERAL_EDITS = {7213: LETHAL_LITERAL_EDIT}
WEAPON_BONUS_FORMAT = '{0:（额外+0.##）;（额外-0.##）;""}'
CLARITY_RESOURCE_EDITS = {
    object_id: (
        ('(+x0%) 受到<color=#00D608FF>幸运一击</color>的伤害<sprite name="Luck">',
         '受到的<color=#00D608FF>幸运一击</color><sprite name="Luck">伤害增加(+x0%)', 1),
        ('•(+x0%) 受到<color=#00D608FF>幸运一击</color>的伤害<sprite name="Luck">',
         '•受到的<color=#00D608FF>幸运一击</color><sprite name="Luck">伤害增加(+x0%)', 1),
    ) for object_id in (56016, 56017)
}
# Reuse the old dynamic patch's sentence structure and current inline tags.
CLARITY_RESOURCE_EDITS[53188] = (
    ('授予(+x0%) 基于<color=#26FF66FF>敏捷</color>的<color=#A61FFFFF>武器</color>的<color=#FFFFFFFF>攻击速度</color>。',
     '使用受<color=#26FF66FF>敏捷</color>加成的<color=#A61FFFFF>武器</color>时，获得(+x0%)<color=#FFFFFFFF>攻击速度</color>。', 2),
)

# StatWrapper.GetDynamicStat uses 1 + (value - 1) * count for ValueType 2.
# StatDescriptionUtility already subtracts 1 for percentage tokens. Reuse that
# renderer for these reviewed 1.01 cases; do not alter the stat values or the
# shared multiplier formatter used by other effects.
CLARITY_RESOURCE_EDITS[52247] = (
    ('你的伙伴<Companion>：每拥有一个<color=#5ECCE3FF>灵魂</color><Soul>，伤害 (xx0x1)。\n<g>（当前加成：(xx0)）</g>',
     '你的伙伴<Companion>：每拥有一个<color=#5ECCE3FF>灵魂</color><Soul>，伤害提高(+x0%x1)。\n<g>（当前加成：(+x0%)）</g>', 1),
    ('你的伙伴<Companion>：每拥有一个<color=#5ECCE3FF>灵魂</color><Soul>，伤害 (xx0x1)。',
     '你的伙伴<Companion>：每拥有一个<color=#5ECCE3FF>灵魂</color><Soul>，伤害提高(+x0%x1)。', 1),
)
CLARITY_RESOURCE_EDITS[52913] = (
    ('(*)<i>每食用一份食物，伤害 (xx0x1) <g>（当前加成：(xx0)）</g></i>',
     '(*)<i>每食用一份食物，伤害提高(+x0%x1) <g>（当前加成：(+x0%)）</g></i>', 2),
)
CLARITY_RESOURCE_EDITS[52381] = (
    ('(xx0)高攻伤害', '最大伤害 (+x0%)', 1),
    ('每点<color=#FF2666FF>力量</color>提供(xx0x1)高攻伤害。\n<color=grey>（当前(xx0)）</color>',
     '每点<color=#FF2666FF>力量</color>使最大伤害提高(+x0%x1)。\n<color=grey>（当前加成：(+x0%)）</color>', 1),
)
CLARITY_RESOURCE_EDITS[53753] = (('(xx0)高攻伤害', '最大伤害 (xx0)', 2),)
PERCENTAGE_RESOURCE_PAIRS = {
    (old, new) for object_id in (52247, 52913, 52381)
    for old, new, _ in CLARITY_RESOURCE_EDITS[object_id]
}

# LethalHitsTagBoxDefinition.GetTooltip, not DamageArgs.CalculateDamageRange.
LETHAL_TOOLTIP_RVA = 0x6B75D0
LETHAL_TOOLTIP_ADDITION = bytes.fromhex('f30f58353c85b801')


def patch_lethal_tooltip(data, sections):
    matches = [s for s in sections if s['rva'] <= LETHAL_TOOLTIP_RVA
               and LETHAL_TOOLTIP_RVA + 8 <= s['rva'] + s['raw_size']]
    if len(matches) != 1 or not matches[0]['flags'] & 0x20000000:
        raise ValueError('Lethal tooltip instruction outside executable section')
    section = matches[0]
    at = section['raw_offset'] + LETHAL_TOOLTIP_RVA - section['rva']
    if data[at:at + 8] != LETHAL_TOOLTIP_ADDITION:
        raise ValueError('Unexpected lethal tooltip display instruction')
    return data[:at] + b'\x90' * 8 + data[at + 8:]
