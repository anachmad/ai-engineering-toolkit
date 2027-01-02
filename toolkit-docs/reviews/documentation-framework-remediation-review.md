# Documentation framework acceptance remediation

Status: draft review; owner decision pending. This record follows `documentation-framework-independent-acceptance.md` and does not replace its historical findings or authorize a release.

| Finding | Remediation and evidence |
| --- | --- |
| F1 hidden documents | BRD, PRD, SRS and ADR validators mask HTML comments before structural checks. `test_hidden_documents_fail` covers the four affected artifact kinds. |
| F2 hidden source IDs | Selected BRD/PRD source extraction excludes comments, fenced code and indented code; malformed closing fences do not terminate code. `test_hidden_sources_cannot_supply_requirement_ids` and `test_cli_rejects_hidden_selected_source_tables` exercise both source types. |
| F3 commented references | SAD/ADR reference checks mask comments while preserving visible links, escaped comment openers, multiline code and tested indented/nested-list cases. The remediation suite exercises hidden and visible links. |
| F4 new scaffold mismatch | New Implementation Plan and Operations Runbook use the approved templates in all profiles; Security Review does so where the profile already requires it. Repeated initialization preserves existing files. `verification.md` is not split and no profile requirement was added. |
| F5 SAD scope reporting | Standard SAD v2 without a selected mode reports `structure_validation: NOT_RUN` and a scope stating structure was not checked. |
| F6 stale validation guide | The guide now refers to the registry's approval scopes and describes optional selected-source ID-presence checks without claiming source authority or semantic verification. |

## Verification

- Red tests reproduced the acceptance findings before the corresponding changes. Additional regression cases were added for comments within multiline code, escaped openers, indented code, list-relative code and nested-list links.
- `python3 -m unittest tests.test_documentation_acceptance_remediation -q` — **13 tests passed**.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` — **168 tests passed** on Linux / Python 3.14.4.
- Independent review of the uncommitted changes prompted additional Markdown cases; after correction the reviewer reported no further concrete material regression in the cases examined.

## Remaining boundaries

Markdown handling is conservative and is not a complete CommonMark parser; unusual nested constructs and external or complex links require manual review. Selected source checks establish supported ID presence only, not authority or semantic correctness. Tests do not establish actual security evidence, independent approval, CI enforcement, production readiness, full cross-project traceability or fresh Codex/Claude end-to-end compatibility. Existing project documents and prior project-owned toolkit snapshots are not rewritten or automatically updated. The overall framework has not received a new owner sign-off by this record.
