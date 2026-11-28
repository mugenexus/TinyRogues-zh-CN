"""Bounded reader for generated Unity type trees used by offline text audits.

The node API is intentionally duck typed so synthetic binary fixtures can test
it without UnityPy or copyrighted game files. Every accepted object must be
consumed exactly. AssetsTools may label List<T> with T's name; the array shape
must take precedence over the scalar type name.
"""

import struct

class ParseError(ValueError):
    pass

def bounded_parse(obj, node, resolve_ref=None, trace=None):
    raw = obj.get_raw_data()
    position = 0
    has_registry = False
    formats = {'SInt8': 'b', 'UInt8': 'B', 'char': 'B', 'short': 'h', 'SInt16': 'h',
               'UInt16': 'H', 'unsigned short': 'H', 'int': 'i', 'SInt32': 'i',
               'UInt32': 'I', 'unsigned int': 'I', 'SInt64': 'q', 'long long': 'q',
               'UInt64': 'Q', 'unsigned long long': 'Q', 'float': 'f', 'double': 'd', 'bool': '?'}
    def take(fmt):
        nonlocal position
        size = struct.calcsize(fmt)
        if position + size > len(raw): raise ValueError('Field beyond object boundary')
        value = struct.unpack_from(obj.reader.endian + fmt, raw, position)[0]
        position += size
        return value
    def read_value(n):
        nonlocal position, has_registry
        align = bool(n.m_MetaFlag & 0x4000)
        array = n.m_Children[0] if n.m_Children and n.m_Children[0].m_Type == 'Array' else None
        # AssetsTools labels some List<T> nodes with T's name. A List<string>
        # therefore has m_Type='string', but its array element is another string;
        # an actual string's array element is char. Inspect shape before scalars.
        vector = array is not None and n.m_Type != 'TypelessData' and not (
            n.m_Type == 'string' and array.m_Children[1].m_Type == 'char')
        if vector:
            size = take('i')
            if not 0 <= size <= min(1000000, len(raw) - position + 1): raise ValueError('Invalid array length')
            value = [read(array.m_Children[1]) for _ in range(size)]
            align |= bool(array.m_MetaFlag & 0x4000)
        elif n.m_Type in formats:
            value = take(formats[n.m_Type])
        elif n.m_Type in ('string', 'TypelessData'):
            size = take('i')
            if not 0 <= size <= len(raw) - position: raise ValueError('Invalid string/blob length')
            value = raw[position:position + size]
            position += size
            if n.m_Type == 'string': value = value.decode('utf8')
            else: value = {'blob_bytes': size}
            align = True
        elif n.m_Type == 'ReferencedObject':
            value = {}
            for child in n.m_Children:
                if child.m_Type == 'ReferencedObjectData':
                    typ = value['type']
                    if typ['class']:
                        if resolve_ref is None: raise ValueError('Managed-reference type resolver required')
                        full = (typ['ns'] + '.' if typ['ns'] else '') + typ['class']
                        value[child.m_Name] = read(resolve_ref(typ['asm'], full))
                else:
                    value[child.m_Name] = read(child)
        else:
            value = {}
            for child in n.m_Children:
                if child.m_Type == 'ManagedReferencesRegistry':
                    if has_registry: continue
                    has_registry = True
                value[child.m_Name] = read(child)
        if align:
            position = (position + 3) // 4 * 4
            if position > len(raw): raise ValueError('Alignment beyond object boundary')
        return value
    stack = []
    def read(n):
        start = position
        stack.append(n.m_Name)
        try:
            value = read_value(n)
            if trace: trace(tuple(stack), n.m_Type, start, position, value)
            return value
        except Exception as exc:
            if isinstance(exc, ParseError): raise
            raise ParseError(f"{chr(46).join(stack)} [{n.m_Type}] at {position:#x}: {exc}") from exc
        finally:
            stack.pop()
    value = read(node)
    if position != len(raw): raise ValueError(f'Incomplete parse: {position}/{len(raw)} bytes')
    return value
