# Independent Phase 2 acceptance recheck

Status: draft review record
Date: 2026-12-04 UTC
Baseline: `a7ec456b18d515bca4c008fc6b3e8f498db9f652` (`origin/main`, PR #8 merged). The reviewed checkout was at `56dcfd0`; `git diff --quiet origin/main HEAD` exited 0, so the trees were identical. This review does not alter implementation or revoke the user's earlier Phase 2 sign-off.

## Recommendation

**CONDITIONAL GO for the previously signed-off, supervised decision-support scope; NO-GO for claiming that alternative configurations enforce mandatory stage gates.** One new major finding needs owner disposition or correction before treating the custom policy mechanism as a reliable enforcement boundary. This is not production or release authorization. Previously accepted limitations continue to apply.

## Criteria and evidence

| Criterion | Result | Evidence and boundary |
| --- | --- | --- |
| Phase 1 behavior | PASS for tested scenarios | Full 145-test suite includes scaffold, preservation, profiles, shared projects and documentation validation. Not proof for all existing snapshots. |
| Register/discover and enable/disable independently | PASS for configuration | `test_new_local_toolkit_registration_does_not_change_engine_or_gates`; declared status and simulated evidence, no actual installation. |
| Consistent routing and roles | PASS for tested declared intents | `test_canonical_roles_and_profile_gates_remain_authoritative`; primary roles and host-normalized CLI output asserted. |
| Missing optional skill | PASS for tested cases | `test_missing_optional_and_risk_fallback` checks fallback, no external execution. |
| Missing mandatory capabilities or evidence | PARTIAL | Default policy blocks absent required skills and `NOT_RUN` gates; see P2-R1: an alternate policy can remove an entire stage gate and obtain a nonblocked decision. |
| Secure Engineering across lifecycle | PASS for guidance and routing | Shared `skills/secure-engineering/SKILL.md` covers discovery through maintenance; instructions are not evidence of execution. |
| Risk classification | PASS for tested cases | `risk --factors '{}' --profile business-critical` returns `high`, unknown factors, and `requires_owner_review: true`; inputs remain operator-supplied. |
| Explicit gate outcomes | PASS for evaluated gates | S1–S5 outcomes and evidence/waiver paths tested. Open critical findings block despite waiver. Applicability of a gate depends on configuration; see P2-R1. |
| Third-party verification policy | PARTIAL | Version pin, digest, review and host evidence are checked as local/self-attested records; publisher, identity, actual commit and execution are not independently verified. |
| Trail of Bits adapters | PARTIAL | Registry and tests declare the three candidates and static-analysis plugin components; no current upstream revalidation, installation or host execution was performed. |
| Findings and waivers | PASS for tested records, PARTIAL assurance | CLI tests cover findings, critical block, reviewer, scope and expiry. Record contents and identities are not independently authenticated. |
| Documentation and canonical standards | PASS for reviewed scope | Both host router adapters point to the shared skill. `quality-gates.yaml` remains authoritative; evaluator explicitly returns `canonical_profile_gates_enforced: false`. |
| Codex and Claude end-to-end | HISTORICAL PASS for four synthetic scenarios; NOT TESTED fresh | Preserved host responses match one another and today's direct CLI outputs. No new native host sessions were run in this review; outputs are model-reproduced JSON, not signed execution logs. |
| Automated positive/negative tests | PASS for covered cases | Full suite: 145 passed. Focused Phase 2: 17 orchestration and 11 remediation tests passed. Tests do not prove external integration or policy integrity. |
| Acceptance evidence | PASS with stated limitations | Commands and outputs below; synthetic attestations are labeled as such. |

## New finding

**P2-R1 — Major: a reviewed-looking custom configuration can omit a mandatory stage gate without a configuration error.** `orchestration/core.py` checks that each declared stage maps to a list of known gates and that release lists all gates, but does not require the non-release stage lists to retain the canonical baseline. `evaluate()` evaluates only the listed gates. Starting from the canonical policy, setting `security.stage_gates.implementation` to `[]`, then evaluating high-risk Business Critical implementation with empty evidence yields exit 0, `gates: []`, `blocked: false`, `decision: REVIEW_REQUIRED`. S2 is omitted rather than recorded as `NOT_RUN` and blocked.

This is a configuration-integrity and decision-support gap, not evidence of an unauthorized production release: the returned decision still states `release_authorized: false`, and the default policy does include S2. The documentation requires owners to review alternative policy and says it may not relax higher-priority policy, but the CLI does not enforce that promise. An incorrect or deliberately weakened supplied configuration could therefore be mistaken for a successful stage check. Existing evidence tests cover missing evidence **for gates that remain listed**, not an omitted mandatory stage mapping.

Reproduce safely with a temporary configuration and evidence file:

```sh
python3 - <<'PY'
import json, subprocess, sys, tempfile
from pathlib import Path
policy = json.loads(Path('standards/orchestration.yaml').read_text())
policy['security']['stage_gates']['implementation'] = []
with tempfile.TemporaryDirectory() as tmp:
    config, evidence = Path(tmp) / 'policy.json', Path(tmp) / 'evidence.json'
    config.write_text(json.dumps(policy))
    evidence.write_text('{"schema_version":1,"gates":{}}')
    result = subprocess.run([sys.executable, '-B', '-m', 'orchestration',
        '--config', str(config), 'evaluate', '--stage', 'implementation',
        '--risk', 'high', '--profile', 'business-critical', '--evidence', str(evidence)],
        capture_output=True, text=True)
    print('exit:', result.returncode)
    print(result.stdout)
PY
```

Observed: exit 0; no evaluated gates; `blocked: false`; `REVIEW_REQUIRED`; `release_authorized: false`.

**Recommended action:** agree a versioned, authoritative minimum mapping and validate custom policies against it, or explicitly mark evaluations with unverified policy integrity as blocked/review-only with a machine-readable unmet mandatory control. Preserve approved intentional overrides via an explicit owner-reviewed policy. Add negative tests for removed stage mappings, altered risk thresholds and profile floors, as applicable; determine the permitted override model before implementation.

## Verification executed

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` — exit 0, **145 tests passed**.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_orchestration -v` — exit 0, **17 tests passed**.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_phase21 -v` — exit 0, **11 tests passed**.
- `python3 -m orchestration risk --factors '{}' --profile business-critical` — exit 0; `high`, unknown factors and `requires_owner_review: true`.
- `python3 -m orchestration route --intent implementation --risk high --host codex --profile business-critical` — exit 1; blocked with `secure-engineering` missing from the supplied inventory. This is not a claim that the skill is absent from the machine.
- `python3 -m orchestration evaluate --stage release --risk high --profile business-critical --evidence examples/security-evidence.json` — exit 1; S1–S5 `NOT_RUN`, `BLOCKED`, `release_authorized: false`.
- Compared all four parsed [historical Codex](evidence/phase-2-review-fixes/codex.json) and [Claude](evidence/phase-2-review-fixes/claude.json) objects with fresh direct CLI outputs using their preserved fixtures: all four host pairs and CLI comparisons matched. This is not a fresh host execution.
- `git diff --quiet origin/main HEAD` and `git diff --check` — exit 0 before writing this report.

## Previously accepted limitations and residual risks

- External skill discovery, source authenticity, pins, native host compatibility and execution are not independently verified. Do not conflate a registry entry with an installed or approved integration.
- Skill and evidence records, reviewer identities and execution claims are operator-attested. `REVIEW_REQUIRED` is not human approval or release authorization; canonical profile gates are described but not automatically enforced by this evaluator or CI.
- Tests used Linux/Python 3.14.4 and synthetic data. Fresh Codex/Claude sessions, external tool execution and other platforms were not tested in this review.
- Existing project-owned snapshots do not automatically receive later toolkit changes. The Phase 3 toolkit lifecycle manager remains outside the scope of this review.
- Historic [sign-off](phase-2-signoff.md) mentions an uncommitted working tree at sign-off time; that is a historical statement, not the current baseline. Sign-off was included in commit `7e9b49c`, and the current checkout matches the merged tree.

No global agent settings, third-party toolkit, production system or existing user draft was modified for this review. No finding was fixed during the review.

## Subsequent remediation of P2-R1

After this review, the owner requested remediation. The current implementation compares custom policies with `standards/orchestration.yaml` and rejects omission of canonical stage gates, redirection of existing routes to stages without their baseline gates, weakening mandatory skill requirements, raised gate risk thresholds, lowered profile/default risk, and omitted or weakened canonical risk factors. Stronger configurations are accepted; default legacy configurations without accepted-skill capability mappings retain their documented behavior. Changes to the canonical policy itself, waiver approvers, identities and evidence still require owner review; the comparison is not authentication or CI enforcement.

- The original reproduction now exits **2** with `error: Custom policy omits canonical security gates for implementation`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` — **147 tests passed** after remediation.
- The new regression cases were observed failing before the corresponding fix and passing afterward. They cover stage omissions, route redirection, mandatory skill requirements, risk thresholds, profile floors and factors, plus a stronger-policy acceptance case.
- A separate reviewer rechecked the uncommitted fix and found no further material bypass in the canonical stage, route binding, threshold or floor checks examined. No fresh host sessions, independent identity checks or external skill execution were included.

The recommendation above records the outcome at review time; this remediation is not a new project release authorization or a replacement for owner acceptance.
