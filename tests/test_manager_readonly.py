import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from manager import core

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run([sys.executable, '-B', '-m', 'manager', *map(str, args)], cwd=ROOT, capture_output=True, text=True)


class ReadOnlyManagerTests(unittest.TestCase):
    def test_doctor_is_read_only_and_does_not_claim_host_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'secret.env').write_text('TOP_SECRET_DO_NOT_PRINT')
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            result = run('doctor', '--path', root, '--agent', 'codex,claude', '--profile', 'standard')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('TOP_SECRET_DO_NOT_PRINT', result.stdout + result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['scope'], 'project')
            self.assertEqual(data['hosts'], ['codex', 'claude'])
            self.assertEqual({item['id'] for item in data['skills']}, {'superpowers', 'gstack'})
            for item in data['skills']:
                self.assertTrue(item['registry_configured'])
                self.assertEqual(item['project_configuration'], 'NOT_VERIFIED')
                self.assertNotIn('configured', item)
                for host in data['hosts']:
                    for key in ('installed', 'loadable', 'invocable', 'hook_trusted', 'workflow_tested', 'compatibility'):
                        self.assertEqual(item['hosts'][host][key], 'NOT_VERIFIED')
            after = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
            self.assertEqual(before, after)

    def test_plan_blocks_unreviewed_provider_and_unknown_effects(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run('plan', '--path', tmp, '--agent', 'codex', '--profile', 'lean')
            self.assertEqual(result.returncode, 1, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['decision'], 'BLOCKED')
            self.assertFalse(data['installation_authorized'])
            for field in ('commands', 'file_changes', 'network', 'hooks'):
                self.assertEqual(data['effects'][field]['status'], 'NOT_VERIFIED')
                self.assertEqual(data['effects'][field]['items'], [])
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_symlink_is_reported_without_following(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            root = Path(tmp); (root / '.agents').symlink_to(external, target_is_directory=True)
            (Path(external) / 'secret').write_text('DO_NOT_READ')
            result = run('doctor', '--path', root, '--agent', 'codex', '--profile', 'standard')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('DO_NOT_READ', result.stdout + result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['project_paths']['.agents/skills']['status'], 'SYMLINK_BLOCKED')
            self.assertEqual((Path(external) / 'secret').read_text(), 'DO_NOT_READ')

    def test_conflicting_path_types_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.agents').mkdir()
            (root / '.agents/skills').write_text('existing user file')
            result = run('doctor', '--path', root, '--agent', 'codex', '--profile', 'standard')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['project_paths']['.agents/skills']['status'], 'CONFLICT')
            self.assertEqual((root / '.agents/skills').read_text(), 'existing user file')

    @unittest.skipUnless(hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY') and os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks, 'safe directory descriptors unavailable')
    def test_path_swap_does_not_follow_symlink(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as external:
            root = Path(tmp)
            (root / '.agents/skills').mkdir(parents=True)
            (Path(external) / 'skills').mkdir()
            root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            original_stat = os.stat
            swapped = []
            def swap_after_stat(path, **kwargs):
                info = original_stat(path, **kwargs)
                if path == '.agents' and not swapped:
                    (root / '.agents').rename(root / '.agents-original')
                    (root / '.agents').symlink_to(external, target_is_directory=True)
                    swapped.append(True)
                return info
            try:
                with patch('manager.core.os.stat', side_effect=swap_after_stat):
                    result = core._observe(root_fd, '.agents/skills', 'directory')
            finally:
                os.close(root_fd)
            self.assertTrue(swapped)
            self.assertEqual(result['status'], 'CONFLICT')

    def test_unsupported_path_api_is_unverified(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(core.os, 'supports_dir_fd', set()):
            result = core.doctor(tmp, ['codex'], 'standard')
            self.assertTrue(all(v['status'] == 'NOT_VERIFIED' for v in result['project_paths'].values()))

    def test_invalid_input_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for extra in (['--agent','unknown','--profile','standard'], ['--agent','codex,codex','--profile','standard'], ['--agent','codex','--profile','lite'], ['--agent','codex','--profile','standard','--scope','global']):
                with self.subTest(extra=extra):
                    self.assertEqual(run('doctor','--path',tmp,*extra).returncode, 2)
            self.assertEqual(run('plan','--path',Path(tmp)/'missing','--agent','codex','--profile','lean').returncode, 2)

    def test_specified_cli_module_is_equivalent(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ['doctor', '--path', tmp, '--agent', 'codex', '--profile', 'lean']
            primary = run(*args)
            alternate = subprocess.run([sys.executable, '-B', '-m', 'manager.cli', *args], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(alternate.returncode, 0, alternate.stderr)
            self.assertEqual(json.loads(primary.stdout), json.loads(alternate.stdout))


if __name__ == '__main__':
    unittest.main()
