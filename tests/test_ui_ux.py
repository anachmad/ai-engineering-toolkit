import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from playbook.artifacts import validate_artifact

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / 'skills/software-engineering-playbook/templates/ui-ux-template.md').read_text()
TABLE = '| Screen / existing ID | Purpose | User / role | Source / status |\n| --- | --- | --- | --- |\n| TBD | TBD | TBD | TBD |'


def run(*args):
    return subprocess.run([sys.executable, '-B', '-m', 'playbook', *map(str, args)], cwd=ROOT, text=True, capture_output=True)


class UiUxTests(unittest.TestCase):
    def check(self, text, root=True, source=None):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            document = base / 'ui.md'
            document.write_text(text)
            if source:
                (base / source).write_text('inventory')
            return validate_artifact(document, 'ui-ux', '1', 'standard', project_root=base if root else None)

    def test_template_and_semantic_boundaries(self):
        result = self.check(TEMPLATE)
        self.assertEqual(result['outcome'], 'WARN')
        self.assertEqual(result['human_approval'], 'NOT_VERIFIED')
        self.assertEqual(result['semantic_review'], 'NOT_RUN')
        self.assertFalse(result['release_authorized'])
        self.assertFalse(result['profile_applicability_enforced'])

    def test_structure_fields_and_tables(self):
        examples = [TEMPLATE.replace('## UX Objectives', '## Wrong'), TEMPLATE.replace('| Owner | TBD |', '| Owner | ** ** |'), TEMPLATE.replace('| Status | draft |', '| Status | finished |'), TEMPLATE.replace('| Date | TBD |', '| Date | 2026-02-30 |'), TEMPLATE.replace('| Title | TBD |', '| Title | TBD |\n| Title | Duplicate |'), TEMPLATE.replace('Acceptance criterion', 'Unknown'), TEMPLATE.replace('| TBD | TBD | TBD | TBD |', '| TBD | | TBD | TBD |', 1), TEMPLATE.replace('## UX Objectives\n\nTBD', '## UX Objectives\n\nNot applicable')]
        for text in examples:
            with self.subTest(text=text):
                self.assertEqual(self.check(text)['outcome'], 'FAIL')

    def test_reference_checks_and_safety(self):
        for source, root, expected, outcome in [('screens.md', True, None, 'FAIL'), ('screens.md', False, None, 'WARN'), ('https://example.org/design', True, None, 'WARN'), ('../escape.md', True, None, 'FAIL'), ('TBD', True, None, 'WARN')]:
            with self.subTest(source=source, root=root):
                result = self.check(TEMPLATE.replace(TABLE, 'Inventory reference: ' + source), root, expected)
                self.assertEqual(result['outcome'], outcome)
                if outcome == 'WARN':
                    self.assertEqual(result['ui_inventory_source_check']['status'], 'NOT_VERIFIED')
        result = self.check(TEMPLATE.replace(TABLE, 'Inventory reference: screens.md'), source='screens.md')
        self.assertEqual(result['ui_inventory_source_check']['status'], 'CHECKED_FILE_EXISTS')
        self.assertEqual(result['human_approval'], 'NOT_VERIFIED')

    def test_metadata_not_applicable_is_rejected(self):
        for field, value in (('Title', 'TBD'), ('Version', 'TBD'), ('Owner', 'TBD'), ('Status', 'draft'), ('Date', 'TBD')):
            with self.subTest(field=field):
                text = TEMPLATE.replace(f'| {field} | {value} |', f'| {field} | **Not applicable — reason** |')
                result = self.check(text)
                self.assertEqual(result['outcome'], 'FAIL')
                self.assertTrue(any('Not applicable is not allowed' in f['message'] for f in result['findings']))

    def test_inventory_label_unverified_and_explicit_path_checked(self):
        for source in ('Figma design v1', 'Figma'):
            with self.subTest(source=source):
                result = self.check(TEMPLATE.replace(TABLE, 'Inventory reference: ' + source))
                self.assertEqual(result['outcome'], 'WARN')
                self.assertEqual(result['ui_inventory_source_check']['status'], 'NOT_VERIFIED')
        for source in ('./missing design', '[design](missing file.md)', './screens'):
            with self.subTest(source=source):
                result = self.check(TEMPLATE.replace(TABLE, 'Inventory reference: ' + source))
                self.assertEqual(result['outcome'], 'FAIL')
                self.assertEqual(result['ui_inventory_source_check']['status'], 'MISSING')

    def test_explicit_local_path_with_url_characters(self):
        for filename in ('design#v1', 'design?v1'):
            with self.subTest(filename=filename):
                text = TEMPLATE.replace(TABLE, 'Inventory reference: ./' + filename)
                self.assertEqual(self.check(text)['ui_inventory_source_check']['status'], 'MISSING')
                found = self.check(text, source=filename)
                self.assertEqual(found['ui_inventory_source_check']['status'], 'CHECKED_FILE_EXISTS')
        for source in ('design#v1.md', 'design?v1.md', '[design](./design#v1.md)'):
            with self.subTest(source=source):
                result = self.check(TEMPLATE.replace(TABLE, 'Inventory reference: ' + source))
                self.assertEqual(result['ui_inventory_source_check']['status'], 'NOT_VERIFIED')

    def test_invalid_alternative_and_hidden_tables(self):
        for replacement in ('Inventory reference:', 'Inventory reference: TBD\n' + TABLE, '<!--\n' + TABLE + '\n-->', '```\n``` fake\n' + TABLE + '\n``` fake\n```', '\n'.join(' \t' + line for line in TABLE.splitlines())):
            with self.subTest(replacement=replacement):
                self.assertEqual(self.check(TEMPLATE.replace(TABLE, replacement))['outcome'], 'FAIL')

    def test_scaffold_both_paths_all_profiles_and_preserves_existing(self):
        for profile in ('lean', 'standard', 'business-critical'):
            for method in ('init', 'set-ui'):
                with self.subTest(profile=profile, method=method), tempfile.TemporaryDirectory() as tmp:
                    base = Path(tmp)
                    args = ['init', '--path', base, '--profile', profile, '--name', 'Sample']
                    if method == 'init':
                        args.append('--ui')
                    result = run(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    doc = base / 'docs/01-requirements/ui-ux.md'
                    if method == 'set-ui':
                        self.assertFalse(doc.exists())
                        manifest = base / '.engineering/project.yaml'
                        result = run('set-ui', '--path', base, '--ui', 'yes', '--apply', '--expected-sha256', hashlib.sha256(manifest.read_bytes()).hexdigest())
                        self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(doc.read_text(), TEMPLATE)
                    self.assertEqual(validate_artifact(doc, 'ui-ux', '1', profile)['outcome'], 'WARN')
                    doc.write_text('Existing user content\n')
                    if method == 'init':
                        result = run(*args)
                    else:
                        manifest = base / '.engineering/project.yaml'
                        result = run('set-ui', '--path', base, '--ui', 'yes', '--apply', '--expected-sha256', hashlib.sha256(manifest.read_bytes()).hexdigest())
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(doc.read_text(), 'Existing user content\n')


if __name__ == '__main__':
    unittest.main()
