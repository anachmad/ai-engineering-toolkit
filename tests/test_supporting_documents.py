import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from playbook.artifacts import validate_artifact

ROOT = Path(__file__).resolve().parents[1]
KINDS = ('implementation-plan', 'test-plan', 'test-report', 'code-review', 'security-review', 'release-plan', 'operations-runbook')


class SupportingDocumentTests(unittest.TestCase):
    def validate(self, kind, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'document.md'
            path.write_text(text)
            return validate_artifact(path, kind, '1', 'standard')

    def test_templates_and_errors(self):
        registry = json.loads((ROOT / 'standards/artifacts-v1.json').read_text())
        for kind in KINDS:
            with self.subTest(kind=kind):
                entry = registry['artifacts'][kind]
                self.assertEqual(entry['status'], 'approved')
                self.assertIn('structure', entry['approval_scope'].lower())
                item = entry['versions']['1']
                contract = json.loads((ROOT / item['contract']).read_text())
                text = (ROOT / item['template']).read_text()
                report = self.validate(kind, text)
                self.assertEqual(report['outcome'], 'WARN')
                self.assertEqual(report['human_approval'], 'NOT_VERIFIED')
                self.assertFalse(report['release_authorized'])
                bad = text.replace('## ' + contract['sections'][1], '## Wrong', 1)
                self.assertEqual(self.validate(kind, bad)['outcome'], 'FAIL')
                if kind != 'code-review':
                    for old, new in (('| Owner | TBD |', '| Owner | |'), ('| Date | TBD |', '| Date | 2025-02-30 |'), ('| Status | draft |', '| Status | invalid |')):
                        self.assertEqual(self.validate(kind, text.replace(old, new))['outcome'], 'FAIL')

    def test_metadata_and_hidden_sections(self):
        p = ROOT / 'skills/software-engineering-playbook/templates/implementation-plan-template.md'
        text = p.read_text()
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope', '<!--\n## Objective & Scope\n-->'))['outcome'], 'FAIL')
        self.assertEqual(self.validate('implementation-plan', text.replace('| Owner | TBD |', '| Owner | Not applicable — no owner |'))['outcome'], 'FAIL')
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\n| Not applicable |'))['outcome'], 'FAIL')
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\n[](#)'))['outcome'], 'FAIL')
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\nNot applicable: [](#)'))['outcome'], 'FAIL')
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\nNot applicable: TBD'))['outcome'], 'FAIL')
        table = '| A | B\n| --- | ---\n| Not applicable | TBD'
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\n' + table))['outcome'], 'FAIL')
        code = '```md\n[](#)\n```'
        self.assertEqual(self.validate('implementation-plan', text.replace('## Objective & Scope\n\nTBD', '## Objective & Scope\n\n' + code))['outcome'], 'WARN')

    def test_profiles_and_shared_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            shared = subprocess.run([sys.executable, '-B', '-m', 'playbook', 'share', '--path', tmp], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(shared.returncode, 0, shared.stderr)
            toolkit = Path(tmp) / '.engineering/toolkit'
            template = toolkit / 'skills/software-engineering-playbook/templates/test-plan-template.md'
            for profile in ('lean', 'standard', 'business-critical'):
                result = subprocess.run([sys.executable, '-B', str(toolkit / 'playbook'), 'validate-artifact', '--artifact', 'test-plan', '--standard-version', '1', '--profile', profile, '--path', str(template)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertEqual(data['outcome'], 'WARN')
                self.assertFalse(data['profile_applicability_enforced'])
                self.assertEqual(data['semantic_review'], 'NOT_RUN')

    def test_approved_detail_tables_are_enforced(self):
        for kind in KINDS:
            contract = json.loads((ROOT / f'standards/{kind}-v1.json').read_text())
            text = (ROOT / f'skills/software-engineering-playbook/templates/{kind}-template.md').read_text()
            if kind != 'code-review':
                self.assertTrue(contract.get('tables'), kind)
            for section, columns in contract.get('tables', {}).items():
                header = '| ' + ' | '.join(columns) + ' |'
                with self.subTest(kind=kind, section=section):
                    self.assertIn(header, text)
                    self.assertEqual(self.validate(kind, text.replace(header, '| invalid |', 1))['outcome'], 'FAIL')

    def test_test_report_result_and_execution_date(self):
        text = (ROOT / 'skills/software-engineering-playbook/templates/test-report-template.md').read_text()
        placeholder = '| TBD | TBD | TBD | TBD |'
        for row in ('| TC-01 | UNKNOWN | evidence | 2026-01-01 |', '| TC-01 | PASS | evidence | 2026-02-30 |'):
            self.assertEqual(self.validate('test-report', text.replace(placeholder, row, 1))['outcome'], 'FAIL')
        report = self.validate('test-report', text.replace(placeholder, '| TC-01 | NOT_RUN | TBD | TBD |', 1))
        self.assertEqual(report['outcome'], 'WARN')
        self.assertFalse(report['release_authorized'])

    def test_table_row_without_leading_pipe_cannot_hide_invalid_cells(self):
        text = (ROOT / 'skills/software-engineering-playbook/templates/test-report-template.md').read_text()
        row = '| TC-01 | PASS | evidence | 2026-01-01 |\nTC-02 | INVALID | | 2026-02-30'
        self.assertEqual(self.validate('test-report', text.replace('| TBD | TBD | TBD | TBD |', row, 1))['outcome'], 'FAIL')

    def test_empty_markdown_link_does_not_satisfy_required_cell(self):
        text = (ROOT / 'skills/software-engineering-playbook/templates/test-plan-template.md').read_text()
        self.assertEqual(self.validate('test-plan', text.replace('| TBD | TBD | TBD | TBD |', '| [](#) | TBD | TBD | TBD |', 1))['outcome'], 'FAIL')

    def test_fence_cannot_join_table_rows_across_blocks(self):
        text = (ROOT / 'skills/software-engineering-playbook/templates/test-plan-template.md').read_text()
        broken = text.replace('| TBD | TBD | TBD | TBD |', '```\nintervening code\n```\n| TBD | TBD | TBD | TBD |', 1)
        self.assertEqual(self.validate('test-plan', broken)['outcome'], 'FAIL')


if __name__ == '__main__':
    unittest.main()
