"""Explicit user terminology preferences, separate from omission fixes."""

PREFERRED_LITERAL_EDITS = {
    18428: ('一无所有者', '无用之人'),
    18608: ('一无所有者', '无用之人'),
    18643: ('一无所有者', '无用之人'),
}
PREFERRED_RESOURCE_EDITS = {
    54863: (('一无所有者职业', '无用之人职业', 1),),
    54886: (('使用一无所有者，在暗影位面击败原初死神。',
             '使用无用之人，在暗影位面击败原初死神。', 1),),
}
PREFERRED_FIELD_COUNT = len(PREFERRED_LITERAL_EDITS) + sum(
    count for edits in PREFERRED_RESOURCE_EDITS.values() for _, _, count in edits)
