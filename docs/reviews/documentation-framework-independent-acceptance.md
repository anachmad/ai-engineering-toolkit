# Independent documentation framework acceptance review

Status: draft review; owner decision pending
Date: 2026-12-05 UTC
Baseline: merged PR #10, `origin/main` at `a48e88a` (reviewed checkout `f52f508`); `git diff --quiet origin/main HEAD` exited 0, confirming identical content. Scope: approved documentation structures, registry, scaffold, deterministic validation, traceability, evidence boundaries, compatibility and test coverage. This is not a release authorization. No implementation was changed during the review.

## Recommendation

**NO-GO for accepting the complete Documentation Standards & Enforcement Framework.** The documented artifacts and selected validators are usable as draft-generation and review aids, but major deterministic gaps allow invisible content or references to be treated as present. Current scaffold output also does not satisfy several newly approved validators. This does not revoke prior Phase 1 or Phase 2 sign-offs; it evaluates the later documentation enhancement against its wider goals.

## Acceptance traceability

| Criterion | Result | Evidence / limits |
| --- | --- | --- |
| Fifteen artifact types registered with standards and templates | PASS for registry coverage | `standards/artifacts-v1.json` indexes 15 approved kinds and versions. The Code Review finding fields are guidance in PR/MR, not a mandatory separate file. Approval of a structure does not establish an individual document's approval. |
| Exact BRD structure | PARTIAL | Canonical contract and regular example exercise 18 headings; F1 shows entirely hidden content can be accepted. |
| Approved structures and fields enforceable | PARTIAL | Selected contracts are checked explicitly through `validate-artifact`, but F1 and F2 demonstrate false success for invisible content. Existing scaffold incompatibilities are described in F4. |
| Templates versioned and old versions protected | PARTIAL | Contracts are indexed by explicit version. Templates are mutable and some versions share a template path; embedded standard version and immutable historical snapshots are not verified. |
| ID and traceability validation | PARTIAL | BRD/PRD local IDs, selected BRD-to-PRD and PRD-to-SRS ID presence, and selected SAD local references are supported. F2 invalidates an assumption of visible source-table membership; project-wide many-to-many traceability and impact analysis remain unimplemented. |
| Quality-gate failure visibility | PARTIAL | JSON outcomes and exit codes distinguish FAIL (1), WARN (0) and invalid input (2). WARN does not authorize release; lifecycle and security gates are not enforced by document validation. |
| Existing workflows and preservation | PASS for tested scenarios | 155 tests passed, including preservation and project-copy tests; F4 shows new scaffold documents do not yet follow three new contracts. No existing project was migrated. |
| External skill cannot silently override mandatory standards | PARTIAL | Shared canonical files and validators exist, but neither a host nor CI is forced to call them. No real external skill was tested here. |
| Codex and Claude interoperability | NOT TESTED end-to-end for this acceptance | Adapters refer to shared definitions and copied-toolkit CLI tests exist. Fresh native host sessions and external integration execution were not run; historical host results do not establish parity for these validators. |
| Automated tests / regressions | PARTIAL | Full suite passed, but the independently reproduced cases F1–F3 were not caught. No blanket claim of zero critical regression. |

## Findings

### F1 — Major: fully commented documents can satisfy required structures

`playbook/brd.py`, `playbook/prd.py`, `playbook/srs.py`, and `playbook/adr.py` parse headings/tables without consistently excluding HTML comments. The shared content check in `playbook/sections.py` does not report missing visible sections when none are detected. Wrapping the entire existing example in `<!-- ... -->` returned **WARN with zero ERRORs** for BRD v2, PRD v3, SRS v1 and ADR v1. Those are invisible Markdown documents, yet the structural check did not fail. Under the same probe Data Model, API, UI/UX and Test Plan returned FAIL.

**Impact:** a draft with no visible required content can appear structurally acceptable. WARN still discloses incompleteness or unverified review, but it does not identify the missing visible content. **Action:** use a shared, context-aware comment/fence handling strategy, preserve code literals, and add negative tests across all affected validators.

### F2 — Major: selected BRD/PRD ID checks can count hidden source rows

`playbook/traceability.py:business_ids` and `product_ids` scan raw Markdown and close fences on a matching prefix even if trailing text means the fence remains open. Both functions returned `BR-001` or `PR-001` from (a) a table entirely inside an HTML comment and (b) a table inside a fenced block containing a non-closing fence line followed by `not closing`. These functions back the PRD `--brd-source` and SRS `--prd-source` checks.

**Impact:** `CHECKED_ID_EXISTENCE` can refer to an ID absent from the visible authoritative source. The source authority and semantic meaning are already explicitly unverified, but visible table membership is the specific claim these options are meant to make. **Action:** fail closed for commented or fenced rows and add CLI-level negative tests for both source types, including inline-code/comment edge cases.

### F3 — Moderate: commented references can create false missing-file errors

`playbook/sad_references.py` scans links without excluding HTML comments. A probe with `<!-- [hidden](missing-review-test.md) -->` returned an ERROR `Local file not found` and a MISSING reference record. ADR and SAD v2 use this checker.

**Impact:** a hidden or retired reference can make a legitimate document fail validation. **Action:** exclude actual comments while retaining literal comment markers inside code and continue to enforce project-root boundaries.

### F4 — Major acceptance gap, known and intentionally deferred: scaffold and new contracts diverge

`playbook init --ui` was run in isolated Lean, Standard and Business Critical projects. For every profile, the generated `docs/03-delivery/plan.md` and `docs/05-operations/runbook.md` failed their corresponding newly approved validators on required headings and tables. Generated `docs/04-quality/security-review.md` also failed for Standard and Business Critical; it is not a Lean required artifact. This is consistent with the explicit earlier decision to leave existing scaffolding unchanged pending separate review; it is not a claim that existing user files were overwritten.

**Impact:** a newly scaffolded document can fail the toolkit's own standard as soon as the owner invokes its validator. **Action:** agree whether missing new files should use the approved canonical templates; update only approved scaffold mappings, test all profiles and keep existing files byte-for-byte unchanged. Decide separately how the combined `verification.md` relates to Test Plan and Test Report.

### F5 — Minor: SAD reports a broader validation scope than was actually run

For SAD v2 under Standard without a selected `sad_mode`, `playbook/artifacts.py` deliberately returns `REVIEW_REQUIRED` without running the structural validator. Its `validation_scope` nevertheless states `SAD structure and local fields`. The status does expose that a selection is needed, but the scope text can be misread. **Action:** report structural validation as NOT_RUN until a mode is selected; preserve the existing review-required behavior.

### F6 — Minor: validation guide contains historical claims in current guidance

The opening of `skills/software-engineering-playbook/references/documentation-validation.md` says remaining artifact structures are proposed, while the current registry approves the 15 entries. It also says PRD source references are not verified, while a later section describes the explicit `--brd-source` option. **Action:** reconcile the introductory text with the registry and qualify source checks as optional ID-presence checks only.

## Verification and reproduction

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` — exit 0, **155 tests passed** on Linux / Python 3.14.4.
- Invoked `python3 -B -m playbook validate-artifact --artifact <kind> --standard-version <latest> --profile standard --path <registered-template>` for all 15 registry kinds. Each exited 0 with WARN and no deterministic ERROR. **SAD v2 did not run structural validation** because Standard mode was not selected; its result was `REVIEW_REQUIRED`. Templates contain `TBD` and are not evidence of complete documents or approvals.
- In temporary projects ran `python3 -B -m playbook init --path <temp>/<profile> --profile <profile> --name Review --ui` for Lean, Standard and Business Critical; Standard additionally used `--sad-mode full`. Each init exited 0. `validate-artifact --artifact implementation-plan`, `--artifact operations-runbook`, and, where generated, `--artifact security-review`, each exited 1 with FAIL as detailed in F4.
- F1 used `validate_artifact` on each example wrapped in an HTML comment inside a temporary directory; outcomes are listed above. F2 used `business_ids` and `product_ids` with synthetic canonical source tables hidden inside comments/fences; both returned the hidden IDs. F3 used `sad_references.check` on a synthetic commented missing link. No real requirements or project files were modified.
- `git diff --quiet origin/main HEAD` and `git diff --check` — exit 0 before this report was written. Only this report was created; unrelated `docs/reviews/filio-pilot-drafts/` was preserved.

## Residual risks and boundaries

Semantic quality, actual test execution, evidence authenticity, approval identity and deployment authorization are not verified. Version migration and immutable standard snapshots, CI enforcement, project-wide impact analysis, and automatic propagation into existing shared toolkit copies remain outside this tested scope. No fresh Codex/Claude host sessions, external toolkit installations, global settings changes or production actions were performed. User approval is required for actual project-specific decisions and substantive changes to approved documents.
