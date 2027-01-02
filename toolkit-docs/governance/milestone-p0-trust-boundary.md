# P0 trust boundary and gate milestone

Status: **draft for authorized review**; proposal only. Owner, authorized reviewers, reviewer authority, freshness period, pilot, platform, and dates: **TBD**. Approval of overall milestone gates does not authorize platform configuration or identify reviewers. This document changes no existing policy and authorizes no implementation, merge, release, or deployment. Phase 1 and Phase 2 approvals remain unchanged. Phase 3 Manager M2 acceptance remains conditional on its outstanding reviews and integration work.

Reference HEAD at drafting: `33af5a32b86e1f6fe367ed5a59bbc5751cb9cd0b`; this is a reference, not an approved baseline. Repository identity and approved baseline: **TBD**.

## Audit objective and present limits

Address C02/A01: local success or WARN must not become false-green merge authorization; A02: profile and risk floors must come from a trusted baseline; A03: evidence and authenticated review must bind to the exact revision and identity; A04: a candidate must not alter the policy or acceptance criteria used to judge itself. The existing local evaluator consumes self-attested evidence and identities, does not enforce canonical profile gates, and does not authorize release. No enforcement is claimed here; platform protections are **NOT_VERIFIED**.

## Proposed trust boundary

An independently reviewed and approved baseline must identify the repository, manifest, profile and risk rules, acceptance criteria, mandatory checks, runner and its provenance, and reviewer and waiver authority. Its identity and change process are TBD. Candidate-controlled files cannot replace or weaken this baseline for their own evaluation. Changes to policy, acceptance criteria, runner, manifest, or authority require independent authorized review under the trusted baseline before a newly approved baseline can be used. Exact mechanism and bootstrap authority: TBD.

The canonical profile floors are lean = low, standard = medium, and business-critical = high. Effective risk is the maximum of assessed risk and the selected profile floor; medium risk alone does not imply selection of Standard. Trusted profile selection and conflict resolution must be established before pilot (TBD); a missing or conflicting trusted profile blocks rather than defaulting to a lower floor. Define whether the evaluated revision is the submitted candidate or the platform-generated merge candidate, including base-branch changes and equivalence rules, before pilot: **TBD**. No result transfers to a changed revision or baseline without re-evaluation.

Each result must record repository, exact revision, baseline identity, runner identity/version, execution environment, check identifier, command, time, outcome, and durable evidence reference. The runner provenance must be authenticated and evidence integrity verified against a trusted issuer; recorded fields alone do not establish either. Trust anchors and verification mechanisms are TBD. Independently authenticated, authorized reviewers must record their identity, decision, time, scope, and exact revision and baseline. Self-attested identity or self-approval is insufficient. Freshness rules are TBD; expired, superseded, mismatched, or otherwise stale evidence and reviews are invalidated and block until renewed. A clean technical result still requires separate authorized review.

Mandatory missing evidence, `FAIL`, `NOT_RUN`, and `WARN` block the proposed gate. Waivers require independently authenticated authorization, scope, reason, expiry, and binding to the exact repository, revision, baseline and control; unauthorized, expired, or out-of-scope waivers block. The current empty waiver allowlist and disabled critical exceptions remain in force until separately approved changes; this proposal grants no waiver authority. If a waiver is separately authorized and valid under the applicable policy, its outcome is WAIVED, distinct from PASS; it cannot be represented as a technical pass. Waiver authority and permitted controls are TBD. Optional provider absence does not block when all mandatory controls are independently satisfied; it cannot substitute for one.

## Synthetic verification matrix

All cases are **NOT_RUN**. Expected outcomes describe the proposal, not observed behavior. Every run must capture the evidence fields above and actual outcomes, including discrepancies.

| Case | Expected result | Control | Status |
| --- | --- | --- | --- |
| Clean technical checks without approval | Block pending separate review | Independent review | NOT_RUN |
| Clean checks followed by authorized independent approval | Eligible for gate acceptance, subject to other conditions | Technical and review separation | NOT_RUN |
| Mandatory evidence missing, FAIL, WARN, or NOT_RUN | Block each | Mandatory result aggregation | NOT_RUN |
| Untrusted, duplicate, or missing evidence | Block each until trusted, unambiguous required evidence is verified | Evidence issuer and integrity | NOT_RUN |
| Missing or conflicting trusted profile | Block | Trusted profile selection | NOT_RUN |
| Unapproved policy-version rollback | Block | Baseline version authority | NOT_RUN |
| Evidence or review stale | Block | Freshness and invalidation | NOT_RUN |
| Revision or baseline mismatch | Block | Exact binding | NOT_RUN |
| Candidate changes after results | Invalidate and block | Revision binding | NOT_RUN |
| Standard profile with assessed low risk | Effective risk is medium | Profile risk floor | NOT_RUN |
| Lean profile with assessed high risk | Effective risk is high | Assessed risk | NOT_RUN |
| Unauthorized profile downgrade or conflicting profile | Block | Trusted profile selection | NOT_RUN |
| Unauthorized policy or acceptance-criteria change | Block | Independently reviewed baseline | NOT_RUN |
| Spoofed identity or self-approval | Block | Authenticated independent authority | NOT_RUN |
| Invalid, expired, or out-of-scope waiver | Block each | Waiver authority and scope | NOT_RUN |
| Optional provider absent; mandatory controls satisfied and review approved | Eligible for gate acceptance | Optional capability separation | NOT_RUN |

## Pilot prerequisites and verification

Before implementation or pilot, obtain authorized review of this design, baseline, scope, identities, freshness, waiver rules, candidate semantics, platform capabilities, and disposable target. An independent administrator must verify both positive and negative protected settings and actual behavior: an eligible candidate can proceed, while each blocking case cannot merge or bypass protection. Record configuration, administrator identity, evidence, and limitations; do not assume permissions or platform features. Agree rollback procedure, responsible owner and restoration verification before configuration; all are TBD. No production or protected settings changes are authorized by this draft.

For review, inspect this document and its diff with `git diff -- toolkit-docs/governance/milestone-p0-trust-boundary.md` (also inspect the file directly if untracked), and check repository state with `git status --short`. For a later implementation, record exact commands, environment, revision, output and evidence references for the synthetic matrix and regression suite `python3 -B -m unittest discover -s tests`. Commands listed here have not been represented as executed test evidence. Authorized reviewers must inspect the proposal and actual results; placeholders are not evidence.

References: [orchestration policy](../../standards/orchestration.yaml), [quality gates](../../standards/quality-gates.yaml), [Phase 2 sign-off](../reviews/phase-2-signoff.md), and [Phase 3 M2 read-only review](../reviews/phase-3-m2-read-only-review.md).
