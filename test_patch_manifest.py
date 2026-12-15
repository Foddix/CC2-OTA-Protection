import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from patch_manifest import apply, derive, digest, write_new, unique_pairs

class PatchTests(unittest.TestCase):
    def setUp(self):
        self.original = b'abcdefghijkl'
        self.modified = b'aBCdefgHIjkl'
        self.manifest = derive(self.original, self.modified, digest(self.original), digest(self.modified), 4)

    def test_roundtrip(self):
        self.assertEqual(apply(self.original, self.manifest), self.modified)
        self.assertEqual(len(self.manifest['edits']), 2)

    def test_reverse(self):
        self.assertEqual(apply(self.modified, self.manifest, reverse=True), self.original)

    def test_wrong_input(self):
        with self.assertRaises(ValueError):
            apply(b'ABCDEFGHIJKL', self.manifest)

    def test_wrong_output_hash(self):
        self.manifest['output_sha256'] = '0'*64
        with self.assertRaises(ValueError):
            apply(self.original, self.manifest)

    def test_overlap_or_wrong_bytes(self):
        for field, value in (('offset', 1), ('before', 'ffff'), ('after', 'ff')):
            m = copy.deepcopy(self.manifest)
            m['edits'][1][field] = value
            with self.assertRaises(ValueError):
                apply(self.original, m)

    def test_wrong_change_count(self):
        with self.assertRaises(ValueError):
            derive(self.original, self.modified, digest(self.original), digest(self.modified), 3)

    def test_exclusive_output(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)/'output'
            write_new(p, self.original)
            with self.assertRaises(FileExistsError):
                write_new(p, self.modified)
            self.assertEqual(p.read_bytes(), self.original)

    def test_symlink_output(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)/'original'; p.write_bytes(self.original)
            link = Path(root)/'link'; link.symlink_to(p)
            with self.assertRaises(FileExistsError):
                write_new(link, self.modified)
            self.assertEqual(p.read_bytes(), self.original)

    def test_publish_failure_leaves_no_output(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'output'
            with patch('patch_manifest.os.fsync', side_effect=OSError('synthetic failure')):
                with self.assertRaises(OSError):
                    write_new(p, self.original)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_dangling_symlink_is_not_replaced(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'output'
            target = Path(root) / 'missing'
            p.symlink_to(target)
            with self.assertRaises(FileExistsError):
                write_new(p, self.original)
            self.assertTrue(p.is_symlink())
            self.assertFalse(target.exists())
            self.assertEqual(list(Path(root).iterdir()), [p])

    def test_bad_types(self):
        for field, value in [('version', True), ('size', 12.0), ('changed_bytes', True), ('edits', None), ('unexpected', 1)]:
            with self.subTest(field=field):
                m = copy.deepcopy(self.manifest); m[field] = value
                with self.assertRaises(ValueError):
                    apply(self.original, m)

    def test_bad_hex(self):
        for value in ('AA', '42 43', '4', '', 42):
            m=copy.deepcopy(self.manifest); m['edits'][0]['after']=value
            with self.assertRaises(ValueError): apply(self.original, m)

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"version":1,"version":1}', object_pairs_hook=unique_pairs)

    def test_noop_and_oversize(self):
        for count in (0, 4097, True):
            with self.assertRaises(ValueError):
                derive(self.original, self.modified, digest(self.original), digest(self.modified), count)

    def test_wrong_reverse_input(self):
        with self.assertRaises(ValueError):
            apply(self.original, self.manifest, reverse=True)

    def test_length_change(self):
        b = self.modified + b'x'
        with self.assertRaises(ValueError):
            derive(self.original, b, digest(self.original), digest(b), 5)

if __name__ == '__main__': unittest.main()
