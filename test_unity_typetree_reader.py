"""Binary regressions for the list/string ambiguity found in real game assets."""
import struct
import unittest
from types import SimpleNamespace

from unity_typetree_reader import bounded_parse


def node(kind, name='value', children=(), align=False):
    return SimpleNamespace(m_Type=kind, m_Name=name, m_Children=list(children),
                           m_MetaFlag=0x4000 if align else 0)


def array(element, kind='vector'):
    return node(kind, children=[node('Array', children=[node('int', 'size'), element], align=True)])


def string(value):
    data = value.encode('utf8')
    return struct.pack('<i', len(data)) + data + b'\0' * (-len(data) % 4)


def obj(raw):
    return SimpleNamespace(get_raw_data=lambda: raw, reader=SimpleNamespace(endian='<'))


class UnityTypeTreeReaderTest(unittest.TestCase):
    def test_list_of_strings_is_not_a_single_string(self):
        # AssetsTools uses 'string' for this List<string> container.
        schema = array(array(node('char'), 'string'), 'string')
        raw = struct.pack('<i', 2) + string('NPC_One') + string('第二条')
        self.assertEqual(bounded_parse(obj(raw), schema), ['NPC_One', '第二条'])

    def test_actual_string_has_char_elements(self):
        self.assertEqual(bounded_parse(obj(string('中文 {0}')), array(node('char'), 'string')), '中文 {0}')

    def test_list_of_ints_takes_priority_over_scalar_name(self):
        schema = array(node('SInt32'), 'SInt32')
        self.assertEqual(bounded_parse(obj(struct.pack('<iii', 2, 19, -7)), schema), [19, -7])

    def test_invalid_lengths_and_trailing_bytes_are_rejected(self):
        for raw, schema in (
            (struct.pack('<i', -1), array(node('SInt32'))),
            (struct.pack('<i', 1000000000), array(node('SInt32'))),
            (struct.pack('<i', 8) + b'bad', array(node('char'), 'string')),
            (string('okay') + b'\0\0\0\0', array(node('char'), 'string')),
        ):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                bounded_parse(obj(raw), schema)

    def test_alignment_and_failure_location(self):
        schema = node('Container', 'Root', [node('UInt8', 'flag', align=True), node('SInt32', 'amount')])
        self.assertEqual(bounded_parse(obj(b'\x01\0\0\0' + struct.pack('<i', 25)), schema),
                         {'flag': 1, 'amount': 25})
        with self.assertRaisesRegex(ValueError, r'Root.amount'):
            bounded_parse(obj(b'\x01\0\0\0'), schema)


if __name__ == '__main__':
    unittest.main()
