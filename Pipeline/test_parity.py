"""Regression checks for the independent release comparison."""

import io
import struct
import unittest
import zipfile
from unittest.mock import patch

if __package__:
    from . import parity
else:
    import parity


def archive(*members, compression=zipfile.ZIP_STORED):
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w', compression=compression) as z:
        for name, content in members:
            z.writestr(name, content)
    data.seek(0)
    return data


class ParityTests(unittest.TestCase):
    def test_nested_recompression(self):
        members = [('a', b'one'), ('b', b'two')]
        for suffix in ('.zipmod', '.pmp'):
            label = 'mod' + suffix
            a = archive((label, archive(*members).getvalue()))
            b = archive((label, archive(*reversed(members), compression=zipfile.ZIP_DEFLATED).getvalue()))
            result = parity.compare(a, b)
            self.assertTrue(result['ok'])
            self.assertEqual(result['identical'], 2)
            self.assertEqual(result['containers'], 1)

    def test_missing_extra_changed(self):
        a = archive(('mod.pmp', archive(('a', b'old'), ('b', b'old')).getvalue()))
        b = archive(('mod.pmp', archive(('a', b'new'), ('B', b'old')).getvalue()))
        result = parity.compare(a, b)
        self.assertFalse(result['ok'])
        self.assertEqual(len(result['differences']), 3)
        self.assertIn('mod.pmp!/a', result['changed'])

    def test_invalid_nested_even_if_identical(self):
        a = archive(('x.zipmod', b'broken'))
        self.assertFalse(parity.compare(a, io.BytesIO(a.getvalue()))['ok'])

    def test_duplicates(self):
        with self.assertWarns(UserWarning):
            a = archive(('file', b'one'), ('file', b'two'))
        self.assertFalse(parity.compare(a, archive(('file', b'two')))['ok'])

    def test_pe_timestamp_only(self):
        a = bytearray(512)
        a[:2] = b'MZ'
        struct.pack_into('<I', a, 60, 128)
        a[128:132] = b'PE\0\0'
        struct.pack_into('<H', a, 148, 224)
        struct.pack_into('<H', a, 152, 0x10B)
        b = a.copy()
        b[136] = 1
        self.assertTrue(parity._same_pe(a, b, 'x.dll'))
        b[-1] = 1
        self.assertFalse(parity._same_pe(a, b, 'x.dll'))
        self.assertFalse(parity._same_pe(b'x', b'y', 'x.dll'))

    def test_unity_identity_and_ordered_edges(self):
        a = {1: ('parent', [2, 3]), 2: ('left', [1]), 3: ('right', [1])}
        b = {5: ('right', [7]), 6: ('left', [7]), 7: ('parent', [6, 5])}
        with patch.object(parity, '_unity_graph', side_effect=lambda graph: graph):
            self.assertTrue(parity._same_unity(a, b))
            b[7] = ('parent', [5, 6])
            self.assertFalse(parity._same_unity(a, b))
            b[7] = ('parent', [6, 5])
            b[6] = ('moved', [7])
            self.assertFalse(parity._same_unity(a, b))


if __name__ == '__main__':
    unittest.main()
