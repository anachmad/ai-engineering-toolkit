# AI Engineering Toolkit roadmap

**Status: draft for review.** The owner accepted the roadmap goals, milestone acceptance gates, and parallel preparation with staged delivery. The first work item is the P0 gate design. Detailed contracts, pilot scope, and execution decisions are subject to authorized review. Owner and reviewer identities, dates, and pilot targets are **TBD**.

The Toolkit will provide a native minimum engineering workflow backed by canonical standards and independent approval. Specialist providers remain optional. Existing Phase 1 and Phase 2 sign-offs govern their accepted scope. Phase 2 evidence and reviewer identities remain self-attested. The Phase 3 Manager M2 read-only implementation is available for review, with final acceptance still conditional.

## Milestones and acceptance gates

| # | Milestone | Acceptance gate and dependency |
| --- | --- | --- |
| 1 | Baseline decisions | Record accepted goals, scope, staged order, role boundaries, and outstanding decisions. Identify the proposed policy and requirements baseline, preserve existing decisions and stable IDs, and record the exact approved revisions after authorized review. |
| 2 | P0 gate and trust-boundary design | Owner and independent authorized reviewer accept the baseline, profile and risk floor rules, evidence binding, runner and approval authority, policy and acceptance-criteria change control, and test matrix below. First increment. Prepare in parallel with milestone 3. |
| 3 | Native `aet-work` fixture | Approve ADR-002, workflow contract, bounded fixture scope, and required hosts before implementation. Demonstrate understand, plan, execute, verify, and hand off on a disposable synthetic fixture, with shared instructions, thin host adapters, positive and negative cases, actual host evidence, and regressions. [Fixture milestone](../workstreams/aet-work/milestone-aet-work.md) |
| 4 | Enforcement MVP on a disposable pilot | Requires milestone 2 acceptance and explicit pilot and platform authorization. Independently verify protected settings and observe the expected merge eligibility for clean and blocked candidates. Record actual evidence and exercise rollback within the pilot. |
| 5 | Execution baseline and delivery slice | Requires accepted fixture and enforcement evidence from milestones 3 and 4. Review the task contract and one architecture constraint, then deliver a bounded synthetic change with linked requirements, runtime behavior, regressions, and independent review. |
| 6 | Agent evaluation and staged pilot | Requires milestone 5 and approval of the evaluation design, privacy scope, budget, hosts, and reviewers. Compare feasible workflows on equivalent synthetic tasks with independent acceptance checks. Record observed quality, violations, cost, and limitations before a promotion decision. |
| 7 | Manager lifecycle | Retain M2 read-only groundwork. Before any authorized provider installation, review publisher, source, pin, license, host/OS compatibility, security, and filesystem effects. Verify install, update, rollback, and uninstall against original Phase 3 AC-08–AC-11 and the four integrations, or record an authorized change to scope. |
| 8 | CI and release project pilots | Requires milestone 4 and explicit approval per project and platform. Verify actual protection, required check source, reviewer rules, bypass permissions, and rollback for the selected project. Use its canonical profile gates and record release decisions from authorized roles. |
| 9 | Ongoing operations | Assign accountable owners and approve monitoring, evidence retention, exception handling, rollback and recovery, and periodic access and policy review. Verify the runbook and applicable recovery steps before operational handoff. |

Milestones 2 and 3 share baseline decisions from milestone 1 and can prepare in parallel. Milestone 3 implementation requires its own review. Milestone 4 depends on the approved gate design and may use a minimal dedicated synthetic fixture while milestone 3 proceeds. Milestones 7 and 8 each require their own authorizations.

## First increment for review

The deliverable is a self-contained draft gate design and verification proposal in a Git-trackable location. It references canonical standards and tracked project evidence. The detailed historical audit drafts may be available only on the original checkout. [P0 trust-boundary proposal](../governance/milestone-p0-trust-boundary.md)

- **A01/C02** A local check result or required `WARN` can be mistaken for approval. Define an aggregate decision that blocks on required warning, failure, `NOT_RUN`, or missing evidence. A clean technical result still requires independent approval.
- **A02** Bind the manifest, canonical policy version, applicability and risk floor to an independently reviewed baseline. Standard with its medium risk floor is the proposed synthetic profile. The approved baseline revision is **TBD**.
- **A03** Bind results and approvals to the repository, exact tested or reviewed candidate revision, trusted baseline version, and authenticated runner or reviewer identity. Record check ID, command, environment, time, outcome, and evidence reference. Require fresh evidence and approval when the candidate or applicable baseline changes. Waivers require authorized identity, permitted scope, rationale, expiry, and candidate revision. Exact candidate revision semantics, waiver policy, and retention are **TBD**.
- **A04** Source policy, acceptance criteria, the check and runner configuration, and the approver roster outside candidate write authority. Evaluate changes to those inputs under the prior trusted baseline and require authorized independent approval before adopting a replacement.

Every proposed test starts **NOT_RUN**. Run these cases only within the approved scope and capture the expected versus actual decision, the deciding control, and evidence for the exact revision.

| Verification case | Expected decision |
| --- | --- |
| Clean candidate, current evidence from trusted check, independent approval | Eligible under verified pilot settings |
| Clean candidate with independent approval missing | `REVIEW_REQUIRED`, merge blocked |
| Required result fails, warns, is missing, was never run, or has expired | `BLOCKED` |
| Evidence or approval belongs to another candidate or baseline, or candidate changes after review | `BLOCKED` pending fresh evidence and approval |
| Profile or risk floor is lowered without independent approval | `BLOCKED` |
| Candidate alters policy, acceptance criteria, gate, or runner without authorization | `BLOCKED` |
| Check result comes from an untrusted runner, or approval comes from the author, an unauthorized identity, or an unauthenticated source | `BLOCKED` |
| Waiver is unauthorized, expired, out of scope, or attached to another revision | `BLOCKED` |

Platform enforcement is **NOT_VERIFIED**. An enforcement claim requires observed results on the authorized disposable pilot with verified required checks, branch protection, reviewer rules, and bypass permissions. Platform, runner, independent reviewer, waiver authority, and rollback owner are **TBD**.

## Scope and stop criteria

Use synthetic inputs in disposable fixtures. Preserve approved documents, existing project snapshots, and canonical policy while preparing the first increment. The owner has authorized merging PRs once applicable tests and gates pass and all required reviews, including independent human approval where required, are recorded. Obtain explicit authorization before platform or protected CI changes, global setting changes, provider installation, production or real project data use, paid evaluation, or release.

Stop the affected milestone when any mandatory check fails or remains unverified, required independent authorized human review is missing, permission is unavailable, or the next step requires unapproved real data, paid budget, or provider installation. Record the blocker and evidence before proceeding to acceptance.

Canonical sources: [documentation standard](../../standards/documentation-standard.md), [quality gates](../../standards/quality-gates.yaml), [orchestration policy](../../standards/orchestration.yaml), [Phase 1 acceptance](../reviews/phase-1-acceptance-recheck.md), [Phase 2 sign-off](../reviews/phase-2-signoff.md), and [M2 read-only review](../reviews/phase-3-m2-read-only-review.md).
