import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.run([sys.executable, '-m', 'playbook', *map(str, args)], cwd=ROOT, capture_output=True, text=True)


class ExistingUIInitTests(unittest.TestCase):
    def test_existing_ui_is_preserved_and_controls_scaffolding(self):
        for ui in ('yes', 'no', 'unknown'):
            with self.subTest(ui=ui), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                args = ('init', '--path', base, '--profile', 'standard', '--name', 'Example')
                self.assertEqual(run(*args).returncode, 0)
                manifest = base / '.engineering/project.yaml'
                data = json.loads(manifest.read_text())
                data['ui'] = ui
                manifest.write_text(json.dumps(data))
                before = manifest.read_bytes()
                result = run(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(manifest.read_bytes(), before)
                self.assertEqual((base / 'docs/01-requirements/ui-ux.md').exists(), ui == 'yes')
                if ui != 'yes':
                    (base / 'docs/01-requirements/business-requirements.md').unlink()
                    snapshot = {p.relative_to(base): p.read_bytes() for p in base.rglob('*') if p.is_file()}
                    self.assertNotEqual(run(*args, '--ui').returncode, 0)
                    self.assertEqual(snapshot, {p.relative_to(base): p.read_bytes() for p in base.rglob('*') if p.is_file()})

    def test_new_project_defaults_to_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run('init', '--path', tmp, '--profile', 'standard', '--name', 'Example')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads((Path(tmp) / '.engineering/project.yaml').read_text())['ui'], 'unknown')
