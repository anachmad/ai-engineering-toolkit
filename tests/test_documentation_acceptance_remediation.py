import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from playbook.artifacts import validate_artifact
from playbook.sad_references import check
from playbook.traceability import business_ids, product_ids

ROOT = Path(__file__).resolve().parents[1]


class DocumentationAcceptanceRemediationTests(unittest.TestCase):
    def test_hidden_documents_fail(self):
        registry = json.loads((ROOT / 'standards/artifacts-v1.json').read_text())['artifacts']
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'hidden.md'
            for kind, version in [('brd', '2'), ('prd', '3'), ('srs', '1'), ('adr', '1')]:
                with self.subTest(kind=kind):
                    example = ROOT / registry[kind]['versions'][version]['example']
                    path.write_text('<!--\n' + example.read_text() + '\n-->')
                    self.assertEqual(validate_artifact(path, kind, version, 'lean')['outcome'], 'FAIL')

    def test_hidden_sources_cannot_supply_requirement_ids(self):
        brd = json.loads((ROOT / 'standards/brd-v1.json').read_text())
        prd = json.loads((ROOT / 'standards/prd-v3.json').read_text())
        cases = [('Business Requirements', business_ids, brd, brd['tables']['Business Requirements'], 'BR-001'), ('Product Requirements', product_ids, prd, prd['requirement_table']['columns'], 'PR-001')]
        for heading, extract, contract, cols, identifier in cases:
            table = '| ' + ' | '.join(cols) + ' |\n| ' + ' | '.join(['---'] * len(cols)) + ' |\n| ' + ' | '.join([identifier] + ['x'] * (len(cols) - 1)) + ' |\n'
            indented = '\n'.join(' \t' + line for line in table.splitlines())
            for source in ('<!--\n## ' + heading + '\n' + table + '-->\n', '## ' + heading + '\n```markdown\n``` not closing\n' + table + '```\n', '## ' + heading + '\n\n' + indented + '\n'):
                with self.subTest(heading=heading, source=source), self.assertRaises(ValueError):
                    extract(source, contract, None)

    def test_cli_rejects_hidden_selected_source_tables(self):
        cases = [('prd', '3', '--brd-source', 'brd', '2'), ('srs', '1', '--prd-source', 'prd', '3')]
        registry = json.loads((ROOT / 'standards/artifacts-v1.json').read_text())['artifacts']
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source.md'
            for kind, version, flag, source_kind, source_version in cases:
                with self.subTest(kind=kind):
                    example = ROOT / registry[source_kind]['versions'][source_version]['example']
                    source.write_text('<!--\n' + example.read_text() + '\n-->')
                    document = ROOT / registry[kind]['versions'][version]['example']
                    result = subprocess.run([sys.executable, '-B', '-m', 'playbook', 'validate-artifact', '--artifact', kind, '--standard-version', version, '--profile', 'standard', '--path', str(document), flag, str(source)], cwd=ROOT, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 2, result.stdout)

    def test_comments_do_not_create_sad_missing_links(self):
        findings, checks = check('<!-- [hidden](missing-review-test.md) -->\n', ROOT / 'examples/sad-example.md', ROOT)
        self.assertFalse(any(f['level'] == 'ERROR' for f in findings))
        self.assertFalse(checks)

    def test_comment_markers_in_multiline_code_do_not_hide_visible_links(self):
        text = 'A `literal\ntext <!--` and [broken](missing-review-test.md)\n'
        findings, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertTrue(any(f['level'] == 'ERROR' for f in findings))
        self.assertTrue(any(c['status'] == 'MISSING' for c in checks))

    def test_fences_inside_comments_do_not_hide_later_comments(self):
        text = '<!--\n```\n-->\n<!-- [hidden](missing-hidden.md) -->\n[visible](missing-visible.md)\n'
        findings, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])
        self.assertTrue(any(f['level'] == 'ERROR' for f in findings))

    def test_escaped_comment_openers_remain_visible(self):
        text = r'\<!-- [visible](missing-visible.md)' + '\n' + r'\\<!-- [hidden](missing-hidden.md) -->' + '\n'
        _, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])

    def test_indented_code_does_not_hide_later_visible_links(self):
        text = '    <!--\n    [sample](missing-hidden.md)\n\n[visible](missing-visible.md)\n'
        _, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])

    def test_nested_list_link_is_not_mistaken_for_code(self):
        text = '- Item\n\n    [visible](missing-visible.md)\n'
        _, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])

    def test_code_inside_list_does_not_hide_following_link(self):
        text = '- item\n\n        <!--\n        [sample](missing-hidden.md)\n\n[visible](missing-visible.md)\n'
        _, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])

    def test_nested_list_item_link_is_visible(self):
        text = '- outer\n\n    - inner\n\n        [visible](missing-visible.md)\n'
        _, checks = check(text, ROOT / 'examples/sad-example.md', ROOT)
        self.assertEqual([c['target'] for c in checks], ['missing-visible.md'])

    def test_standard_sad_unselected_mode_reports_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sad.md'; path.write_text('not a SAD')
            result = validate_artifact(path, 'sad', '2', 'standard')
            self.assertEqual(result['sad_applicability'], 'REVIEW_REQUIRED')
            self.assertEqual(result['structure_validation'], 'NOT_RUN')
            self.assertNotIn('SAD structure and local fields', result['validation_scope'])

    def test_scaffold_new_documents_follow_approved_contracts_and_preserve_existing(self):
        cases = [('implementation-plan', 'docs/03-delivery/plan.md'), ('security-review', 'docs/04-quality/security-review.md'), ('operations-runbook', 'docs/05-operations/runbook.md')]
        for profile in ('lean', 'standard', 'business-critical'):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                run = [sys.executable, '-B', '-m', 'playbook', 'init', '--path', str(base), '--profile', profile, '--name', 'Review']
                result = subprocess.run(run, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                for kind, name in cases:
                    path = base / name
                    if not path.exists():
                        self.assertEqual((profile, kind), ('lean', 'security-review'))
                        continue
                    self.assertEqual(validate_artifact(path, kind, '1', profile)['outcome'], 'WARN')
                    path.write_text('Existing approved content\n')
                self.assertEqual(subprocess.run(run, cwd=ROOT, capture_output=True).returncode, 0)
                for _, name in cases:
                    path = base / name
                    if path.exists():
                        self.assertEqual(path.read_text(), 'Existing approved content\n')


if __name__ == '__main__':
    unittest.main()
