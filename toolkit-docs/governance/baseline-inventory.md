# Milestone 1 baseline inventory

Status: draft for authorized review. This inventory records observed references, not an approved baseline. Repository identity, owner, independent authorized human reviewer and approval: **TBD / NOT_VERIFIED**.

## Revision and sources

- `git merge-base HEAD origin/main`: `33af5a32b86e1f6fe367ed5a59bbc5751cb9cd0b` (local `origin/main` reference; remote freshness NOT_VERIFIED).
- Work branch HEAD at inventory: `7e21c3809faff52ebbc66b25318112d0ead53862`. Neither hash is an approved policy baseline.
- Manifest: [.engineering/project.yaml](../../.engineering/project.yaml) declares `standard`, UI `no`, standards path `standards`, draft status and full SAD. At the observed reference revision, the manifest and listed standards are proposed policy inputs only; approved source revisions are TBD. Canonical standards include [orchestration](../../standards/orchestration.yaml), [quality gates](../../standards/quality-gates.yaml), [profiles](../../standards/profiles.yaml), and [documentation standard](../../standards/documentation-standard.md). The canonical Standard profile risk floor is medium. Standard is the proposed synthetic profile; trusted selection and its approved revision are TBD.
- Tracked direction and proposal: [roadmap](../roadmap/project-roadmap.md), [P0 trust boundary](milestone-p0-trust-boundary.md), and [fixture milestone](../workstreams/aet-work/milestone-aet-work.md). Existing stable IDs and decisions must be preserved. The tracked [architecture integration specification](../specifications/AI_Engineering_Toolkit_Architecture_Integration_Spec_v1.md), including its AC IDs, is a candidate proposed requirements baseline; it is not an approved baseline. The policy and requirements baseline and its exact approved revisions remain TBD.

## Direction and boundaries

The roadmap records owner acceptance of goals, milestone gates, parallel preparation and staged delivery. P0 gate design is the first increment; detailed contracts, pilot scope and execution decisions require authorized review. Native minimum workflow and optional specialist providers are the broad direction. Milestone 2 and fixture preparation can proceed in parallel after baseline decisions; fixture implementation needs its own approval. Enforcement requires milestone 2 acceptance and explicit disposable pilot and platform authorization. Later delivery, evaluation, Manager lifecycle, project pilots and operations have the dependencies and gates in the roadmap. The roadmap records authorization to merge only once applicable tests and gates pass and required reviews are recorded; this is not evidence that those conditions are met.

A clean technical result still needs independent approval. Required WARN, failure, missing or unrun evidence blocks under the proposal. Baseline policy, risk floor, evidence binding, runner and approval authority, change control and test matrix require authorized acceptance. Platform enforcement is **NOT_VERIFIED**; pilot platform, target, trust anchors, runner, reviewer, waiver authority, rollback owner and evidence are **TBD**. No platform operation is authorized by this inventory.

## Existing decisions and limitations

- [Phase 1 acceptance](../reviews/phase-1-acceptance-recheck.md): user sign-off recorded, individual name and role absent. Accepted scope includes initialization and host observations with stated limits; release enforcement and later phases were excluded. Historical 28-test result is not a current check.
- [Phase 2 sign-off](../reviews/phase-2-signoff.md): user accepted router, evaluator and reviewed fixes, with individual name and role absent. Evidence and identities are self-attested; integrations remain unverified, and the original sign-off did not claim a separate independent acceptance re-review of fixes; any later review is a separate record. Historical 56-test result is not a current check.
- [Phase 3 M2 review](../reviews/phase-3-m2-read-only-review.md): read-only implementation is available for review; final acceptance is conditional. Local fixture results do not establish provenance, installation safety or cross-platform behavior. Historical 194-test result is not a current check.

## Evidence matrix

| Item | Evidence or status | Remaining decision |
| --- | --- | --- |
| Broad direction and staged gates | Roadmap records owner acceptance | Named owner and authorized reviewers TBD |
| Exact baseline | Git references above | Authorized policy and requirements revisions and approval TBD |
| Profile and risk | Manifest standard; canonical medium floor; Standard proposed for synthetic use | Trusted selection and approval TBD |
| Human review | Prior sign-offs record unnamed user | Independent reviewer identity, authority and current approval NOT_VERIFIED |
| P0 verification | Proposal matrix cases NOT_RUN | Approved scope, actual candidate-bound outcomes and trusted evidence TBD |
| Check suite | Current execution NOT_RUN | Applicable suite, runner, exact revision and actual results TBD |
| Platform | Protection and merge behavior NOT_VERIFIED | Explicit pilot authorization, settings, independent observation and rollback evidence TBD |
| Fixture | Contract and ADR-002 draft | Scope, hosts and independent approval TBD |

Ignored local material includes `docs/00-governance/` through selected numbered documentation directories, `docs/adr/ADR-002-native-minimum-workflow.md`, dated audit and workflow proposals and reviews, local pilot draft directories, and `reference/`. These are ignored and untracked, so a normal clone will not contain them. Their presence here is not approval or shared evidence; review provenance and authorize any intended publication separately.

## Milestone 1 exit checklist

- [ ] Identify accountable owner and independent authorized reviewer; record their authority and decisions.
- [ ] Review and accept goals, scope, staged order and role boundaries, including outstanding decisions.
- [ ] Identify canonical policy and requirements sources and preserve existing approved documents and stable IDs.
- [ ] Resolve trusted profile, risk floor and baseline selection; record exact approved revisions and evidence.
- [ ] Record unresolved pilot, platform, runner, evidence, waiver, freshness, candidate semantics and rollback decisions as TBD.
- [ ] Identify required checks and available evidence, including independent review evidence; do not treat historical runs as current passes. Pilot results belong to later gates.
- [ ] Obtain authorized review of this inventory and record approval before claiming milestone 1 complete.
