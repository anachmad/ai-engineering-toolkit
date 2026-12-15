import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from orchestration.core import tree_hash

ROOT = Path(__file__).resolve().parent.parent


def run(project, content, digest):
    return subprocess.run([sys.executable, '-B', '-m', 'manager', 'check-content', '--path', str(project), '--content', content, '--expected-sha256', digest], cwd=ROOT, text=True, capture_output=True)


def run_locked(project, provider='gstack', host='codex'):
    return subprocess.run([sys.executable, '-B', '-m', 'manager', 'check-locked-content', '--path', str(project), '--content', 'candidate', '--provider', provider, '--agent', host], cwd=ROOT, text=True, capture_output=True)


class ContentTests(unittest.TestCase):
    def test_locked_content_selects_exact_entry_and_reports_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            candidate = root / 'candidate'
            candidate.mkdir()
            (candidate / 'SKILL.md').write_text('local fixture')
            (root / '.engineering').mkdir()
            lockfile = root / '.engineering/toolchain.lock.json'
            entry = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': tree_hash(candidate)}
            lockfile.write_text(json.dumps({'schema_version': 1, 'entries': [entry]}))
            before = lockfile.read_bytes()
            result = run_locked(root)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['content_comparison'], 'MATCH')
            self.assertEqual(report['expected_digest_source'], 'PROJECT_LOCKFILE_UNVERIFIED')
            self.assertEqual(report['publisher_identity'], 'NOT_VERIFIED')
            self.assertFalse(report['installation_authorized'])
            self.assertEqual(lockfile.read_bytes(), before)
            self.assertEqual(json.loads(run_locked(root, host='claude').stdout)['content_comparison'], 'NOT_VERIFIED')
            (candidate / 'SKILL.md').write_text('modified')
            self.assertEqual(json.loads(run_locked(root).stdout)['content_comparison'], 'MISMATCH')

    def test_invalid_lock_does_not_inspect_content(self):
        from manager import lock
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with patch('manager.content.check') as verify:
                report = lock.check_content(root, 'candidate', 'gstack', 'codex')
            verify.assert_not_called()
            self.assertEqual(report['content_comparison'], 'NOT_VERIFIED')

    def test_lock_changed_during_comparison_invalidates_result(self):
        from manager import lock
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            lockfile = root / '.engineering/toolchain.lock.json'
            entry = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}
            data = {'schema_version': 1, 'entries': [entry]}
            lockfile.write_text(json.dumps(data))
            def mutate(*args):
                entry['tree_sha256'] = 'c' * 64
                lockfile.write_text(json.dumps(data))
                return {'content_comparison': 'MATCH', 'blockers': []}
            with patch('manager.content.check', side_effect=mutate):
                report = lock.check_content(root, 'candidate', 'gstack', 'codex')
            self.assertEqual(report['content_comparison'], 'NOT_VERIFIED')
            self.assertIn('Lockfile or policy changed during content inspection', report['blockers'])
    def test_matches_existing_tree_hash_but_never_authorizes_install(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp)
            content = project / 'candidate'
            (content / 'a').mkdir(parents=True)
            (content / 'a/x').write_bytes(b'example')
            (content / 'a.txt').write_bytes(b'other')
            digest = tree_hash(content)
            result = run(project, 'candidate', digest)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['content_comparison'], 'MATCH')
            self.assertEqual(report['publisher_identity'], 'NOT_VERIFIED')
            self.assertEqual(report['decision'], 'BLOCKED')
            self.assertFalse(report['installation_authorized'])
            self.assertEqual(json.loads(run(project, 'candidate', '0' * 64).stdout)['content_comparison'], 'MISMATCH')

    def test_rejects_symlink_and_traversal(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            (root / 'candidate').mkdir()
            (root / 'candidate/link').symlink_to(outside)
            for target in ('candidate', '../outside', str(Path(outside))):
                result = run(root, target, 'a' * 64)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(json.loads(result.stdout)['content_comparison'], 'NOT_VERIFIED')

    def test_file_size_bound_and_file_change_block(self):
        from manager import content
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'candidate').mkdir()
            (root / 'candidate/file').write_bytes(b'hello')
            with patch.object(content, 'MAX_FILE_BYTES', 4):
                self.assertEqual(content.check(root, 'candidate', 'a' * 64)['content_comparison'], 'NOT_VERIFIED')
            real_read = os.read
            changed = []
            def mutate(fd, size):
                data = real_read(fd, size)
                if data and not changed:
                    (root / 'candidate/file').write_bytes(b'changed')
                    changed.append(True)
                return data
            with patch('manager.content.os.read', side_effect=mutate):
                self.assertEqual(content.check(root, 'candidate', 'a' * 64)['content_comparison'], 'NOT_VERIFIED')
            self.assertTrue(changed)

    def test_item_limit_hardlink_and_directory_swap_block(self):
        from manager import content
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            candidate = root / 'candidate'
            (candidate / 'nested').mkdir(parents=True)
            (candidate / 'nested/file').write_text('local')
            with patch.object(content, 'MAX_ITEMS', 1):
                self.assertEqual(content.check(root, 'candidate', 'a' * 64)['content_comparison'], 'NOT_VERIFIED')
            os.link(candidate / 'nested/file', candidate / 'hardlink')
            self.assertEqual(content.check(root, 'candidate', 'a' * 64)['content_comparison'], 'NOT_VERIFIED')
            (candidate / 'hardlink').unlink()
            (Path(outside) / 'secret').write_text('DO_NOT_READ')
            original = content._open_dir
            swapped = []
            def swap(fd, name):
                if name == 'nested' and not swapped:
                    (candidate / 'nested').rename(candidate / 'old')
                    (candidate / 'nested').symlink_to(outside, target_is_directory=True)
                    swapped.append(True)
                return original(fd, name)
            with patch('manager.content._open_dir', side_effect=swap):
                report = content.check(root, 'candidate', 'a' * 64)
            self.assertEqual(report['content_comparison'], 'NOT_VERIFIED')
            self.assertNotIn('DO_NOT_READ', json.dumps(report))
            self.assertTrue(swapped)

    def test_item_limit_counts_nested_and_sibling_entries_together(self):
        from manager import content
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'candidate/a').mkdir(parents=True)
            (root / 'candidate/a/nested').write_text('x')
            (root / 'candidate/b').write_text('y')
            with patch.object(content, 'MAX_ITEMS', 2):
                report = content.check(root, 'candidate', 'a' * 64)
            self.assertEqual(report['content_comparison'], 'NOT_VERIFIED')
            self.assertIn('Content exceeds item limit', report['blockers'])


if __name__ == '__main__':
    unittest.main()
