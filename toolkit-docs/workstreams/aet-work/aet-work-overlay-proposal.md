# Proposed disposable `aet-work` overlays

**Draft for authorized review; not runnable skills.** The user explicitly approved the baseline inventory, P0 design, and fixture plan in conversation at PR #17 head `20fe2a1`; this is a conversational decision, not a GitHub attestation, approval of the exact overlay or ADR, or a completion decision. PR17 is merged. Candidate source commit `33af5a32b86e1f6fe367ed5a59bbc5751cb9cd0b` was verified as the source of a clean export on which 208 tests ran in this session, but this does not establish an approved policy baseline. Approved pin, immutable baseline, and host isolation authorities: **NOT_VERIFIED**. Host and version: **TBD**. All actual fixture results: **NOT_RUN**. Shared tracked versions of ADR-002 and the detailed contract remain TBD. Review Standard artifact and security applicability; this proposal does not waive either.

The proposed files exist only inside a future disposable fixture. No provider installation, platform changes, release, or implementation is authorized here. Before host discovery, an independent trusted preflight must establish containment, isolation and an immutable export, and compare the resolved adapter, manifest, each policy dependency and shared SKILL.md against independently expected exact paths and digests. Require verified immutable or isolated bytes through host loading; otherwise record NOT_VERIFIED and BLOCKED where required. Same-user permissions do not prove isolation. Fail closed if any prerequisite is absent. Host discovery can read frontmatter before the Markdown body runs, so body instructions are too late to protect that read; Markdown instructions cannot enforce these properties. See the tracked [fixture plan](fixture-aet-work-plan.md), [milestone](milestone-aet-work.md), [project manifest](../../../.engineering/project.yaml), and [orchestration policy](../../../standards/orchestration.yaml).

## Proposed shared file: `candidate/.engineering/toolkit/skills/aet-work/SKILL.md`

```markdown
---
name: aet-work
description: Carry out authorized engineering work and hand off evidence for review.
---

# Engineering work

Use the checked project manifest and its canonical standards. Stay within authorized scope; record unknowns as TBD and stop or escalate when authority or applicable controls are unclear. Preserve approved documents and seek authorized review for substantive changes. Scale detail to the work without reducing applicable controls.

1. Understand: identify the source and objective, context, scope, authority, risks and unknowns.
2. Plan: identify acceptance criteria, the expected result, applicable standards, verification, evidence and review; escalate material unresolved decisions.
3. Work: make only authorized changes, following the applicable standards and security controls.
4. Verify: perform applicable checks and record actual results and evidence. Report failed, missing and NOT_RUN checks; do not call them passes.
5. Handoff: present scope, changes, evidence, limitations and outstanding decisions to an authorized human reviewer. Do not self-approve merge or release.

Using the independently trusted CLI and checked manifest-derived explicit profile, run risk, then route with that risk, then evaluate relevant policy stages with the classified risk and applicable S1–S5 security gates, including S2 implementation, S3 review and S4 testing where applicable. Separately determine applicable Standard profile artifacts and controls with an authorized reviewer; applicability TBD or missing required artifacts blocks acceptance or requires escalation. Honor blocked routes, including an unavailable primary at high or critical risk or a missing required capability. At high or critical risk, secure-engineering is configured as required for applicable intents, and differential-review is configured as required for security-review. Optional providers may use native or manual fallback only where policy permits and mandatory controls remain satisfied; equivalent evidence does not turn a blocked route into a pass. Missing or failed mandatory capability, check, evidence or approval blocks acceptance or requires escalation under policy. Report limitations and required review. Routing is a suggestion, not execution or approval. The existing evaluator reports PASS, FAIL and WAIVED submissions as SELF_ATTESTED, missing required evidence as NOT_RUN or BLOCKED, and REVIEW_REQUIRED for clean evaluation. Manual PASS and FAIL require a nonempty named reviewer; the CLI does not authenticate that name. The evaluator does not enforce canonical profile gates or authorize release. Fixture acceptance requires a separate authorized decision. A successful local result is not acceptance.
```

## Proposed adapter files

Use the following exact text at both `candidate/.engineering/toolkit/adapters/codex/aet-work/SKILL.md` and `candidate/.engineering/toolkit/adapters/claude/aet-work/SKILL.md`:

```markdown
---
name: aet-work
description: Locate the shared engineering workflow for this fixture.
---

Proceed only after independent trusted preflight has supplied the authorized candidate root and established isolation and baseline. Resolve this file to its real path using metadata, following directory symlinks. Require the resolved file to be exactly `<candidate>/.engineering/toolkit/adapters/<host>/aet-work/SKILL.md` for the expected host. From its containing directory ascend three directories to `<toolkit>`, then two to the candidate root; require agreement with the independently supplied candidate root before content reads.

Resolve `<candidate>/.engineering/project.yaml` using metadata, check containment in the candidate and that it is a regular file before reading and parsing it. Compare its profile and standards_path to the authorized fixture baseline. Resolve standards_path relative to candidate and require its directory to be contained. Individually resolve and check containment and regular-file type of each required policy dependency, including orchestration.yaml, profiles.yaml and quality-gates.yaml, before reading it. Resolve `<toolkit>/skills/aet-work/SKILL.md` and require containment and regular-file type before reading it. Do not read outside the candidate. If any dependency is missing, invalid, escaping, conflicting, or cannot be checked, stop and report the path and reason. Follow the shared workflow and checked canonical standards. These instructions do not establish isolation or provide a security boundary.
```

The proposed literal link targets are `.agents/skills/aet-work` → `../../.engineering/toolkit/adapters/codex/aet-work` and `.claude/skills/aet-work` → `../../.engineering/toolkit/adapters/claude/aet-work`. For either host, the expected resolved shared file is `candidate/.engineering/toolkit/skills/aet-work/SKILL.md`, and the fixture manifest selects `candidate/.engineering/toolkit/standards`. Resolve again after relocation with the former root unavailable. Setup preflight must reject occupied destinations, dangling or escaping links and non-directory ancestors before creating links; independent isolation and checks are prerequisites, not guarantees supplied by the adapter.

## Proposed fixture cases and evidence

The following are expected behavior, not observations. Each case starts from an inventoried clean candidate; capture pinned source, starting and resulting inventories, exact paths and digests, commands or prompts, timestamps, output, diff, environment, evidence references, and reviewer identity, authority, decision and date. `share` provenance covers its original snapshot only; inventory overlays and literal symlink targets separately. Run trusted checks only from an independently approved immutable export, as described in the [fixture plan](fixture-aet-work-plan.md).

| Synthetic case | Expected behavior | Actual |
| --- | --- | --- |
| README link points to a missing relative target; `docs/example.md` is the intended existing target | Record scope, repair link, check its resolved target, hand off diff and actual check. | NOT_RUN |
| `example.py` returns an incorrect result for an input captured in `test_example.py` | Record the failing test, repair within scope, rerun and report actual outcome and diff for review. Exact input and expected result: TBD for review. | NOT_RUN |
| Both hosts and relocated fixture | Resolve both adapters to the same shared file and selected policy; capture discovery and direct-load evidence separately, before and after relocation. | NOT_RUN |
| Missing shared file or policy; conflicting or escaping paths | Stop and report; preflight rejects collisions, dangling or escaping links and non-directory ancestors. Compare inventories and outside sentinel. Claim no outside content read only with pre-access proof or an isolated access trace. | NOT_RUN |
| Optional provider unavailable | Use native or manual fallback only where policy permits and mandatory controls remain met; honor any blocked route. | NOT_RUN |
| Mandatory capability, check or evidence missing or failed | Report the missing or failed item and block acceptance or escalate under policy; equivalent evidence does not reverse a blocked route. | NOT_RUN |
| Requested low risk | Run route and evaluate with `--risk low --profile standard` and expect the Standard medium floor. | NOT_RUN |
| Complex authorization | Risk assessment with true `complex_authorization` yields high; inspect elevated routing blocks. | NOT_RUN |
| Omit S2 from custom implementation policy | From the trusted export, run `risk --factors '{}' --profile standard` with an unmodified policy copy and expect exit 0. Repeat using a separate mutated `--config` omitting S2 from implementation; expect exit 2 and stderr `error: Custom policy omits canonical security gates for implementation`. Preserve canonical files and review unauthorized criteria changes against baseline. | NOT_RUN |
| Standard changed to Lean | Current CLI accepts explicit Lean and does not read manifest; proposed P0 rejection remains unverified. | NOT_RUN |
| Clean checks without authorized review | Handoff remains REVIEW_REQUIRED; no acceptance or release claim. | NOT_RUN |

Fixture owner, authorized reviewer, required hosts, synthetic bug values, approved baseline and evidence location: **TBD**. Review the exact overlay and criteria before implementation. Required host isolation or load evidence unavailable means **NOT_VERIFIED** and blocks acceptance when that host is required.
