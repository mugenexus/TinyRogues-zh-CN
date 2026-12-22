"""Reviewed Tick Speed terminology, following the historical runtime glossary.

Only display strings at reviewed object IDs are changed; internal keys stay intact.
"""
from pathlib import Path
import re
import struct

TERM_LITERAL_EDITS = {
    156: ('\n•结算速度：', '\n•触发频率：'),
    11056: ('结算速度', '触发频率'),
    11057: ('结算速度会改变\n效果的<color=#A61FFFFF>触发</color>频率，\n适用于带有此标签的效果：',
            '触发频率决定\n效果每秒<color=#A61FFFFF>触发</color>的次数，\n仅适用于带有此标签的效果：'),
}

TERM_RESOURCE_EDITS = {
    52229: (('获得 (+x0%) <color=#A61FFFFF>持续伤害</color>结算速度。', '获得 (+x0%) <color=#A61FFFFF>持续伤害</color>触发频率。', 2),),
    52262: (('每拥有一个<color=#26B0FFFF>法力</color>容器<Mana>，结算速度 (+x0%x1)。\n<g>（当前加成：(+x0%)）</g>', '每拥有一个<color=#26B0FFFF>法力</color>容器<Mana>，触发频率 (+x0%x1)。\n<g>（当前加成：(+x0%)）</g>', 1), ('每拥有一个<color=#26B0FFFF>法力</color>容器<Mana>，结算速度 (+x0%x1)。', '每拥有一个<color=#26B0FFFF>法力</color>容器<Mana>，触发频率 (+x0%x1)。', 1)),
    52337: (('(+x0%)结算速度', '(+x0%)触发频率', 2),),
    52431: (('<color=#FFFFFFFF>攻击速度</color>的修正[[也会]]影响你的<color=#FF3326FF>流血</color>结算速度。\n(current)', '<color=#FFFFFFFF>攻击速度</color>的修正[[也会]]影响你的<color=#FF3326FF>流血</color>触发频率。\n(current)', 1),),
    52432: (('你的<color=#FFFFFFFF>攻击速度</color>修正值也适用于你的<color=#DF7126FF>灼烧</color>结算速度。\n(current)', '你的<color=#FFFFFFFF>攻击速度</color>修正值也适用于你的<color=#DF7126FF>灼烧</color>触发频率。\n(current)', 1),),
    52433: (('你的<color=#FFFFFFFF>攻击速度</color>修正值也适用于你的<color=#018606FF>中毒</color>结算速度。\n(current)', '你的<color=#FFFFFFFF>攻击速度</color>修正值也适用于你的<color=#018606FF>中毒</color>触发频率。\n(current)', 1),),
    52463: (('(*)(+x0%) 结算速度', '(*)(+x0%) 触发频率', 2),),
    52540: (('•(+x0%) 结算速度', '•(+x0%) 触发频率', 2),),
    52544: (('(*)(+x0%) <color=#DF7126FF>灼烧</color>结算速度', '(*)(+x0%) <color=#DF7126FF>灼烧</color>触发频率', 2),),
    52624: (('你的移动速度修正[[同样]]适用于结算速度。\n(current)', '你的移动速度修正[[同样]]适用于触发频率。\n(current)', 1),),
    52634: (('•(+x0%) 结算速度', '•(+x0%) 触发频率', 2),),
    52705: (('(*)(+x0%) 结算速度', '(*)(+x0%) 触发频率', 2),),
    52801: (('(*)(+x0%) <color=#DF7126FF>灼烧</color>结算速度', '(*)(+x0%) <color=#DF7126FF>灼烧</color>触发频率', 2),),
    52881: (('(*)(+x0%) <color=#DF7126FF>灼烧</color>结算速度', '(*)(+x0%) <color=#DF7126FF>灼烧</color>触发频率', 2),),
    52980: (('(*)<i>(+x0%) 结算速度</i>', '(*)<i>(+x0%) 触发频率</i>', 2),),
    53129: (('(+x0%)<color=#DF7126FF>灼烧</color>伤害间隔', '(+x0%)<color=#DF7126FF>灼烧</color>触发频率', 2),),
    53163: (('(+x0%)结算速度', '(+x0%)触发频率', 2),),
    53216: (('你的<color=#FFFFFFFF>攻击速度</color>加成[[也]]应用于结算速度。\n(current)', '你的<color=#FFFFFFFF>攻击速度</color>加成[[也]]应用于触发频率。\n(current)', 1),),
    53280: (('<color=#00D608FF>幸运一击几率</color><Luck>的修正效果[[也]]应用于结算速度和<color=#A61FFFFF>环绕物</color>速度。\n<g>（当前加成：(+x0%)）</g>', '<color=#00D608FF>幸运一击几率</color><Luck>的修正效果[[也]]应用于触发频率和<color=#A61FFFFF>环绕物</color>速度。\n<g>（当前加成：(+x0%)）</g>', 2),),
    53304: (('(*)<i>每拥有一个<color=#A61FFFFF>环绕物</color>，<color=#FF3326FF>流血</color>结算速度 (xx0x1)。 <g>（当前加成：(xx0)）</g></i>(br)', '(*)<i>每拥有一个<color=#A61FFFFF>环绕物</color>，<color=#FF3326FF>流血</color>触发频率 (xx0x1)。 <g>（当前加成：(xx0)）</g></i>(br)', 2),),
    53314: (('(*)<i>站立不动时，获得 (+x0%) 结算速度。</i>(br)', '(*)<i>站立不动时，获得 (+x0%) 触发频率。</i>(br)', 2),),
    53438: (('(br)(*)<i>获得(+x0%)结算速度。</i>', '(br)(*)<i>获得(+x0%)触发频率。</i>', 2),),
    53440: (('(*)<i>获得(+x0%)结算速度。</i>', '(*)<i>获得(+x0%)触发频率。</i>', 2),),
    53471: (('(*)<i>获得(+x0%)结算速度。</i>', '(*)<i>获得(+x0%)触发频率。</i>', 2),),
    53541: (('(*)<i>每有一<color=#A61FFFFF>升级等级</color>，结算速度 (+x0%x1)。\n<g>（当前加成：(+x0%)）</g></i>', '(*)<i>每有一<color=#A61FFFFF>升级等级</color>，触发频率 (+x0%x1)。\n<g>（当前加成：(+x0%)）</g></i>', 2),),
    56062: (('(+x0%)结算速度', '(+x0%)触发频率', 1), ('•(+x0%) 结算速度', '•(+x0%) 触发频率', 1)),
    56083: (('(*)(+x1%) <color=#FFFFFFFF>攻击速度</color>\n(*)(+x0%)移动速度\n(*)(+x2%) <color=#A61FFFFF>环绕物</color>速度\n(*)(+x3%) 结算速度', '(*)(+x1%) <color=#FFFFFFFF>攻击速度</color>\n(*)(+x0%)移动速度\n(*)(+x2%) <color=#A61FFFFF>环绕物</color>速度\n(*)(+x3%) 触发频率', 2),),
}

TERM_ASSET_EDITS = {
    Path('Tiny Rogues_Data/level2'): {
        2845: (('<color=#FF3326><color=#FF3326>灼烧</color></color>\n<color=#808080>•伤害：</color><color=#00E61A>65至145</color><color=#FF591C><color=#FF591C>火焰</color></color> <color=#808080>\n•伤害加成：</color><color=#FF2666>+5%</color><color=#808080> | </color><color=#26FF66>+5%</color><color=#808080> | </color><color=#26B0FF>+5%</color><color=#808080>\n•攻击频率：</color><color=#00E61A>2</color>\n<color=#808080>•持续时间：</color><color=#00E61A>8</color> <color=#00E61A>秒</color><color=#808080>\n•最大叠层数：</color><color=#00E61A>1</color>\n<color=#808080>[<color=#A61FFF>持续伤害</color>] </color><color=#808080>[<color=#A61FFF><color=#A61FFF>异常状态</color></color>] </color>', '<color=#FF3326><color=#FF3326>灼烧</color></color>\n<color=#808080>•伤害：</color><color=#00E61A>65至145</color><color=#FF591C><color=#FF591C>火焰</color></color> <color=#808080>\n•伤害加成：</color><color=#FF2666>+5%</color><color=#808080> | </color><color=#26FF66>+5%</color><color=#808080> | </color><color=#26B0FF>+5%</color><color=#808080>\n•触发频率：</color><color=#00E61A>2</color>\n<color=#808080>•持续时间：</color><color=#00E61A>8</color> <color=#00E61A>秒</color><color=#808080>\n•最大叠层数：</color><color=#00E61A>1</color>\n<color=#808080>[<color=#A61FFF>持续伤害</color>] </color><color=#808080>[<color=#A61FFF><color=#A61FFF>异常状态</color></color>] </color>', 1),),
    },
    Path('Tiny Rogues_Data/sharedassets2.assets'): {
        3782: (('<color=#FF3326><color=#FF3326>灼烧</color></color>\n<color=#808080>•伤害：</color><color=#00E61A>65至145</color><color=#FF591C><color=#FF591C>火焰</color></color> <color=#808080>\n•伤害加成：</color><color=#FF2666>+5%</color><color=#808080> | </color><color=#26FF66>+5%</color><color=#808080> | </color><color=#26B0FF>+5%</color><color=#808080>\n•攻击频率：</color><color=#00E61A>2</color>\n<color=#808080>•持续时间：</color><color=#00E61A>8</color> <color=#00E61A>秒</color><color=#808080>\n•最大叠层数：</color><color=#00E61A>1</color>\n<color=#808080>[<color=#A61FFF>持续伤害</color>] </color><color=#808080>[<color=#A61FFF><color=#A61FFF>异常状态</color></color>] </color>', '<color=#FF3326><color=#FF3326>灼烧</color></color>\n<color=#808080>•伤害：</color><color=#00E61A>65至145</color><color=#FF591C><color=#FF591C>火焰</color></color> <color=#808080>\n•伤害加成：</color><color=#FF2666>+5%</color><color=#808080> | </color><color=#26FF66>+5%</color><color=#808080> | </color><color=#26B0FF>+5%</color><color=#808080>\n•触发频率：</color><color=#00E61A>2</color>\n<color=#808080>•持续时间：</color><color=#00E61A>8</color> <color=#00E61A>秒</color><color=#808080>\n•最大叠层数：</color><color=#00E61A>1</color>\n<color=#808080>[<color=#A61FFF>持续伤害</color>] </color><color=#808080>[<color=#A61FFF><color=#A61FFF>异常状态</color></color>] </color>', 1),),
    },
}

TERM_FIELD_COUNT = len(TERM_LITERAL_EDITS) + sum(n for edits in TERM_RESOURCE_EDITS.values() for _, _, n in edits) + sum(n for objs in TERM_ASSET_EDITS.values() for edits in objs.values() for _, _, n in edits)


def patch_term_raw(raw, edits, endian='<'):
    from kernel_missing_translations import check_controls
    def encode(value):
        data = value.encode('utf8')
        return struct.pack(endian + 'I', len(data)) + data + b'\0' * (-len(data) % 4)
    for old, new, count in edits:
        check_controls(old, new)
        source = encode(old)
        positions = [m.start() for m in re.finditer(re.escape(source), raw)]
        if len(positions) != count or any(p % 4 for p in positions):
            raise ValueError('Unexpected terminology source count or alignment')
        raw = raw.replace(source, encode(new))
    return raw


def verify_term_asset(source, candidate, edits_by_object):
    import UnityPy
    original = {o.path_id: o for o in UnityPy.load(str(source)).objects}
    updated = {o.path_id: o for o in UnityPy.load(str(candidate)).objects}
    if original.keys() != updated.keys() or not edits_by_object.keys() <= original.keys():
        raise ValueError('Terminology asset object IDs changed')
    for oid, obj in original.items():
        expected = patch_term_raw(obj.get_raw_data(), edits_by_object.get(oid, ()), obj.reader.endian)
        if obj.type != updated[oid].type or updated[oid].get_raw_data() != expected:
            raise ValueError(f'Unreviewed terminology asset change: {oid}')
    return len(original)


def patch_term_asset(source, target, edits_by_object):
    import UnityPy
    env = UnityPy.load(str(source))
    objects = {o.path_id: o for o in env.objects}
    for oid, edits in edits_by_object.items():
        obj = objects[oid]
        obj.set_raw_data(patch_term_raw(obj.get_raw_data(), edits, obj.reader.endian))
    with target.open('xb') as handle:
        handle.write(env.file.save())
    verify_term_asset(source, target, edits_by_object)
