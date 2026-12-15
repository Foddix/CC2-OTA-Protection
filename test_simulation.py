import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import patch_manifest as pm
import simulate as sim


class OfflineTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / 'input'
        self.manifest = self.root / 'edits.json'
        self.lab = self.root / 'simulation'
        self.active = self.lab / 'active.copy'
        self.backup = self.lab / 'baseline.copy'
        self.original = b'abcdefghijklmnoPQRSTUVWXYZ'
        self.modified = b'ABCDEFGHijklmnoPqrstuvwxYZ'
        self.source.write_bytes(self.original)
        profile = mock.patch.multiple(pm, SIZE=len(self.original),
                                      INPUT=pm.digest(self.original), OUTPUT=pm.digest(self.modified))
        profile.start()
        self.addCleanup(profile.stop)
        self.edits = pm.derive(self.original, self.modified, pm.INPUT, pm.OUTPUT, pm.CHANGED)
        self.manifest.write_text(json.dumps(self.edits))
        sim.initialize(self.lab, self.source)

    def activate(self):
        return sim.simulate(self.lab, 'activate', manifest=self.manifest, opt_in=True)

    def test_persistence_and_independent_rollback(self):
        self.assertEqual(self.activate(), 'modified')
        self.assertEqual(self.active.read_bytes(), self.modified)
        self.assertEqual(self.backup.read_bytes(), self.original)
        self.manifest.unlink()
        self.assertEqual(sim.simulate(self.lab, 'rollback'), 'baseline')
        self.assertEqual(sim.simulate(self.lab, 'rollback'), 'baseline')
        self.assertEqual(self.source.read_bytes(), self.active.read_bytes())
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_refuse_initialization_over_existing_directory(self):
        self.activate()
        with self.assertRaises(FileExistsError):
            sim.initialize(self.lab, self.source)
        self.assertEqual(self.active.read_bytes(), self.modified)

    def test_unknown_profile(self):
        self.source.write_bytes(self.modified)
        with self.assertRaises(ValueError):
            sim.initialize(self.root / 'other', self.source)
        self.assertFalse((self.root / 'other').exists())
        self.edits['output_sha256'] = 'f' * 64
        self.manifest.write_text(json.dumps(self.edits))
        with self.assertRaises(ValueError):
            self.activate()
        self.assertEqual(self.active.read_bytes(), self.original)

    def test_corrupt_edit_with_pinned_hash(self):
        self.edits['edits'][0]['after'] = '00' * 8
        self.manifest.write_text(json.dumps(self.edits))
        with self.assertRaises(ValueError):
            self.activate()
        self.assertEqual(self.active.read_bytes(), self.original)

    def test_opt_in_and_double_activation(self):
        for value in (False, None, 1, 'true'):
            with self.assertRaises(ValueError):
                sim.simulate(self.lab, 'activate', manifest=self.manifest, opt_in=value)
        self.activate()
        with self.assertRaises(ValueError):
            self.activate()
        self.assertEqual(self.backup.read_bytes(), self.original)

    def test_unrecognized_active_is_preserved(self):
        self.active.write_bytes(b'new release')
        for action in ('status', 'activate', 'rollback'):
            with self.assertRaises(ValueError):
                sim.simulate(self.lab, action, manifest=self.manifest, opt_in=True)
        self.assertEqual(self.active.read_bytes(), b'new release')

    def test_bad_backup_blocks_rollback(self):
        self.activate()
        self.backup.write_bytes(b'bad')
        with self.assertRaises(ValueError):
            sim.simulate(self.lab, 'rollback')
        self.assertEqual(self.active.read_bytes(), self.modified)

    def test_reject_links_and_executable_copies(self):
        self.active.chmod(0o700)
        with self.assertRaises(ValueError):
            self.activate()
        self.active.chmod(0o600)
        self.active.unlink()
        self.active.symlink_to(self.source)
        with self.assertRaises(ValueError):
            self.activate()
        self.active.unlink()
        os.link(self.backup, self.active)
        with self.assertRaises(ValueError):
            self.activate()
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_reject_git_and_shared_outputs(self):
        git = self.root / 'review'
        git.mkdir(mode=0o700)
        (git / '.git').touch()
        with self.assertRaises(ValueError):
            pm.write_new(git / 'copy', self.original)
        self.lab.chmod(0o755)
        with self.assertRaises(ValueError):
            self.activate()

    def test_reject_special_input_and_oversized_manifest(self):
        self.manifest.unlink()
        os.mkfifo(self.manifest)
        with self.assertRaises(ValueError):
            self.activate()
        self.manifest.unlink()
        self.manifest.write_bytes(b' ' * (pm.MANIFEST_LIMIT + 1))
        with self.assertRaises(ValueError):
            self.activate()

    def test_duplicate_keys_in_nested_edits(self):
        self.manifest.write_text(json.dumps(self.edits).replace('"offset":', '"offset":0,"offset":'))
        with self.assertRaises(ValueError):
            self.activate()

    def test_concurrent_access(self):
        with sim.locked(self.lab):
            with self.assertRaises(BlockingIOError):
                self.activate()
        self.assertEqual(self.activate(), 'modified')

    def test_exclusive_racing_writers(self):
        path = self.root / 'output'

        def writer(data):
            try:
                pm.write_new(path, data)
                return data
            except FileExistsError:
                return None

        with concurrent.futures.ThreadPoolExecutor(4) as threads:
            results = list(threads.map(writer, [bytes([i]) * 10000 for i in range(8)]))
        self.assertEqual([x for x in results if x is not None], [path.read_bytes()])
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_failed_stage_never_publishes(self):
        dest = self.root / 'new'
        with mock.patch.object(os, 'fsync', side_effect=OSError):
            with self.assertRaises(OSError):
                pm.write_new(dest, self.original)
        self.assertFalse(dest.exists())
        self.assertFalse(list(self.root.glob('.cc2-*')))

    def test_interrupted_switch(self):
        with mock.patch.object(os, 'replace', side_effect=OSError):
            with self.assertRaises(OSError):
                self.activate()
        self.assertEqual(sim.simulate(self.lab, 'status'), 'baseline')
        self.assertFalse(list(self.lab.glob('.cc2-*')))
        self.activate()
        with mock.patch.object(os, 'replace', side_effect=OSError):
            with self.assertRaises(OSError):
                sim.simulate(self.lab, 'rollback')
        self.assertEqual(sim.simulate(self.lab, 'status'), 'modified')

    def test_error_after_rename_recheck(self):
        with mock.patch.object(pm, 'sync_dir', side_effect=OSError):
            with self.assertRaises(OSError):
                self.activate()
        self.assertEqual(sim.simulate(self.lab, 'status'), 'modified')
        self.assertEqual(sim.simulate(self.lab, 'rollback'), 'baseline')

    def test_destination_directory_replaced_during_stage(self):
        original_dir = self.root / 'publish'
        original_dir.mkdir(mode=0o700)
        moved_dir = self.root / 'moved'
        real_fsync = os.fsync
        moved = False

        def swap(fd):
            nonlocal moved
            real_fsync(fd)
            if not moved:
                moved = True
                original_dir.rename(moved_dir)
                original_dir.mkdir(mode=0o700)

        with mock.patch.object(os, 'fsync', side_effect=swap):
            with self.assertRaises(ValueError):
                pm.write_new(original_dir / 'output', self.original)
        self.assertEqual(list(original_dir.iterdir()), [])
        self.assertEqual(list(moved_dir.iterdir()), [])

    def test_simulation_directory_replaced_during_activation(self):
        moved_dir = self.root / 'moved-simulation'
        real_fsync = os.fsync
        moved = False

        def swap(fd):
            nonlocal moved
            real_fsync(fd)
            if not moved:
                moved = True
                self.lab.rename(moved_dir)
                self.lab.mkdir(mode=0o700)
                self.active.write_bytes(b'other directory')

        with mock.patch.object(os, 'fsync', side_effect=swap):
            with self.assertRaises(ValueError):
                self.activate()
        self.assertEqual(self.active.read_bytes(), b'other directory')
        self.assertEqual((moved_dir / 'active.copy').read_bytes(), self.original)
        self.assertFalse(list(moved_dir.glob('.cc2-*')))

    def test_private_copy_permissions_checked_on_open_descriptor(self):
        path = self.root / 'private-copy'
        path.write_bytes(self.original)
        path.chmod(0o644)
        with self.assertRaises(ValueError):
            pm.read_regular(path, private_copy=True)
        path.chmod(0o600)
        self.assertEqual(pm.read_regular(path, private_copy=True), self.original)

    def test_process_exit_before_atomic_replace(self):
        code = (
            'import os, sys; from pathlib import Path; import patch_manifest as pm; import simulate; '
            f'pm.INPUT={pm.INPUT!r}; pm.OUTPUT={pm.OUTPUT!r}; pm.SIZE={pm.SIZE}; '
            'os.replace=lambda *args, **kwargs: os._exit(73); '
            'simulate.simulate(Path(sys.argv[1]), "activate", manifest=Path(sys.argv[2]), opt_in=True)'
        )
        result = subprocess.run([sys.executable, '-B', '-c', code, str(self.lab), str(self.manifest)],
                                capture_output=True, timeout=10, cwd=Path(__file__).parent)
        self.assertEqual(result.returncode, 73)
        self.assertEqual(sim.simulate(self.lab, 'status'), 'baseline')
        self.assertEqual(self.activate(), 'modified')
        self.assertEqual(sim.simulate(self.lab, 'rollback'), 'baseline')

    def cli(self, module, *args, expected=0, synthetic=True):
        # Only the test process substitutes a fixture. No override in the CLI.
        fixture = (f'pm.INPUT={pm.INPUT!r}; pm.OUTPUT={pm.OUTPUT!r}; pm.SIZE={pm.SIZE}; '
                   if synthetic else '')
        code = f'import patch_manifest as pm; import simulate; {fixture}{module}.main()'
        result = subprocess.run([sys.executable, '-B', '-c', code, *args], text=True,
                                capture_output=True, timeout=10, cwd=Path(__file__).parent)
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertNotIn(str(self.root), result.stderr)
        return result.stdout.strip()

    def test_cli_separate_processes(self):
        lab = self.root / 'another'
        modified = self.root / 'candidate'
        modified.write_bytes(self.modified)
        manifest = self.root / 'review.json'
        rebuilt = self.root / 'rebuilt'
        recovered = self.root / 'recovered'
        self.cli('pm', 'derive', self.source, modified, manifest)
        self.assertEqual(self.cli('pm', 'apply', self.source, manifest, rebuilt, '--opt-in'), pm.OUTPUT)
        self.assertEqual(self.cli('pm', 'reverse', rebuilt, manifest, recovered), pm.INPUT)
        self.assertEqual(recovered.read_bytes(), self.original)
        self.assertEqual(rebuilt.read_bytes(), self.modified)
        self.assertEqual(self.cli('simulate', 'init', lab, self.source), 'baseline')
        self.assertEqual(self.cli('simulate', 'activate', lab, manifest, '--opt-in'), 'modified')
        self.assertEqual(self.cli('simulate', 'status', lab), 'modified')
        self.assertEqual(self.cli('simulate', 'rollback', lab), 'baseline')
        self.assertEqual(self.cli('simulate', 'status', lab), 'baseline')

    def test_cli_rejects_mismatches_and_missing_consent(self):
        self.cli('simulate', 'activate', self.lab, self.manifest, expected=2)
        self.cli('simulate', 'activate', self.lab, self.manifest, '--opt', expected=2)
        self.cli('pm', 'apply', self.source, self.manifest, self.root / 'copy', expected=2)
        self.cli('pm', 'apply', self.source, self.manifest, self.root / 'copy', '--opt-in',
                 expected=1, synthetic=False)
        self.assertFalse((self.root / 'copy').exists())
        self.cli('simulate', 'status', self.lab, expected=1, synthetic=False)
        self.assertEqual(self.active.read_bytes(), self.original)


if __name__ == '__main__':
    unittest.main()
