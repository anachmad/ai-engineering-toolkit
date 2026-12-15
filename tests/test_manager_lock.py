import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from manager import lock as lock_module

ROOT = Path(__file__).resolve().parent.parent


def run(project):
    return subprocess.run([sys.executable, '-B', '-m', 'manager', 'check-lock', '--path', str(project)], cwd=ROOT, text=True, capture_output=True)


class LockTests(unittest.TestCase):
    def test_optional_review_evidence_is_self_attested_not_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            entry = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}
            evidence = {key: 'local review reference' for key in ('reviewer', 'publisher', 'instructions', 'executables', 'dependencies', 'permissions', 'network', 'hooks', 'license')}
            entry['review'] = evidence
            path = root / '.engineering/toolchain.lock.json'
            path.write_text(json.dumps({'schema_version': 1, 'entries': [entry]}))
            report = json.loads(run(root).stdout)
            self.assertEqual(report['format_status'], 'VALID')
            self.assertEqual(report['pin_evidence'][0]['review_evidence'], 'SELF_ATTESTED')
            self.assertFalse(report['installation_authorized'])
            evidence['publisher'] = ''
            path.write_text(json.dumps({'schema_version': 1, 'entries': [entry]}))
            self.assertEqual(json.loads(run(root).stdout)['format_status'], 'INVALID')

    def test_registry_pin_evidence_is_explicit_and_does_not_prove_origin(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            entry = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://example.invalid/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}
            (root / '.engineering/toolchain.lock.json').write_text(json.dumps({'schema_version': 1, 'entries': [entry]}))
            policy = {'skills': {'gstack': {'source': entry['source'], 'approved_commit': None, 'approved_tree_sha256': None}}}
            with patch('manager.lock.orchestration.policy', return_value=policy):
                report = lock_module.check(root)
                self.assertEqual(report['pin_evidence'][0]['commit_registry_comparison'], 'NO_APPROVED_PIN')
                self.assertEqual(report['pin_evidence'][0]['tree_registry_comparison'], 'NO_APPROVED_PIN')
                policy['skills']['gstack'].update(approved_commit='a' * 40, approved_tree_sha256='b' * 64)
                report = lock_module.check(root)
                self.assertEqual(report['pin_evidence'][0]['commit_registry_comparison'], 'MATCHES_REGISTRY')
                self.assertEqual(report['pin_evidence'][0]['tree_registry_comparison'], 'MATCHES_REGISTRY')
                self.assertEqual(report['source_assurance'], 'NOT_VERIFIED')
                self.assertFalse(report['installation_authorized'])
                policy['skills']['gstack']['approved_tree_sha256'] = 'c' * 64
                self.assertEqual(lock_module.check(root)['format_status'], 'INVALID')

    def test_optional_lock_integration_reports_missing_coverage_without_changing_default(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            entry = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}
            (root / '.engineering/toolchain.lock.json').write_text(json.dumps({'schema_version': 1, 'entries': [entry]}))
            base = [sys.executable, '-B', '-m', 'manager']
            for command in ('doctor', 'plan'):
                args = [command, '--path', str(root), '--agent', 'codex,claude', '--profile', 'standard']
                legacy = subprocess.run(base + args, cwd=ROOT, capture_output=True, text=True)
                self.assertNotIn('lockfile', json.loads(legacy.stdout))
                checked = subprocess.run(base + args + ['--check-lock'], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(checked.returncode, 1)
                data = json.loads(checked.stdout)
                self.assertEqual(data['lockfile']['format_status'], 'VALID')
                self.assertEqual(data['lockfile']['coverage']['gstack']['codex'], 'PRESENT_UNVERIFIED')
                self.assertEqual(data['lockfile']['coverage']['gstack']['claude'], 'MISSING')
                self.assertEqual(data['lockfile']['coverage']['superpowers']['codex'], 'MISSING')
                self.assertFalse(data['installation_authorized'])
                self.assertEqual(data['decision'], 'BLOCKED')

    def test_optional_lock_integration_handles_invalid_lock(self):
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run([sys.executable, '-B', '-m', 'manager', 'doctor', '--path', temp, '--agent', 'codex', '--profile', 'lean', '--check-lock'], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            data = json.loads(result.stdout)
            self.assertEqual(data['lockfile']['format_status'], 'INVALID')
            self.assertEqual(data['lockfile']['coverage']['gstack']['codex'], 'NOT_VERIFIED')
            self.assertEqual(data['decision'], 'BLOCKED')

    def test_synthetic_lock_is_structurally_valid_but_never_authorizes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            directory = root / '.engineering'
            directory.mkdir()
            lock = directory / 'toolchain.lock.json'
            content = {'schema_version': 1, 'entries': [{'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}]}
            lock.write_text(json.dumps(content))
            before = lock.read_bytes()
            result = run(root)
            self.assertEqual(result.returncode, 1, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data['format_status'], 'VALID')
            self.assertEqual(data['decision'], 'BLOCKED')
            self.assertFalse(data['installation_authorized'])
            self.assertEqual(data['source_assurance'], 'NOT_VERIFIED')
            self.assertEqual(lock.read_bytes(), before)

    def test_missing_and_invalid_lock_block(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            for content in (None, '{"schema_version":1,"schema_version":1,"entries":[]}', '{"schema_version":2,"entries":[]}', '{"schema_version":1,"entries":[]}'):
                lock = root / '.engineering/toolchain.lock.json'
                if content is not None:
                    lock.write_text(content)
                result = run(root)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(json.loads(result.stdout)['decision'], 'BLOCKED')

    def test_symlink_not_followed(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            (root / '.engineering').symlink_to(outside, target_is_directory=True)
            (Path(outside) / 'toolchain.lock.json').write_text('SECRET_DATA')
            result = run(root)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn('SECRET_DATA', result.stdout + result.stderr)

    def test_invalid_entry_and_registry_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            lock = root / '.engineering/toolchain.lock.json'
            valid = {'provider_id': 'gstack', 'host': 'codex', 'scope': 'project', 'source': 'https://github.com/garrytan/gstack', 'resolved_commit': 'a' * 40, 'tree_sha256': 'b' * 64}
            for changes in ({'source': 'https://example.com'}, {'provider_id': 'unknown'}, {'host': 'unknown'}, {'scope': 'global'}, {'resolved_commit': 'short'}, {'tree_sha256': 'b' * 63}):
                with self.subTest(changes=changes):
                    lock.write_text(json.dumps({'schema_version': 1, 'entries': [dict(valid, **changes)]}))
                    result = run(root)
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(json.loads(result.stdout)['format_status'], 'INVALID')
            lock.write_text(json.dumps({'schema_version': 1, 'entries': [valid, valid]}))
            self.assertEqual(json.loads(run(root).stdout)['format_status'], 'INVALID')

    def test_large_lock_and_final_symlink_block(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            (root / '.engineering').mkdir()
            lock = root / '.engineering/toolchain.lock.json'
            lock.write_bytes(b' ' * 131073)
            self.assertEqual(json.loads(run(root).stdout)['format_status'], 'INVALID')
            lock.unlink()
            target = Path(outside) / 'secret'
            target.write_text('SECRET_DATA')
            lock.symlink_to(target)
            result = run(root)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn('SECRET_DATA', result.stdout + result.stderr)

    def test_excessive_json_nesting_is_reported_as_blocked(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.engineering').mkdir()
            (root / '.engineering/toolchain.lock.json').write_text('[' * 2000 + ']' * 2000)
            result = run(root)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)['format_status'], 'INVALID')


if __name__ == '__main__':
    unittest.main()
