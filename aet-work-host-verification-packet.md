# `aet-work` host verification packet

**Draft for independent review. Final acceptance BLOCKED.** Both Codex and Claude were selected for this fixture in conversation. The user explicitly approved the fixture plan at PR #17 head and selections 1A, 2A, 3A and 4A for the PR #18 overlay. Individual identity and independent platform attestation remain NOT_VERIFIED; these approvals do not authenticate the policy or pilot, and source trust and test evidence remain pending. This packet is preparation only; no host execution is authorized by this draft. All cases in the per-host matrix are NOT_RUN. Reviewer role was selected in conversation; individual identity, authority and decision remain NOT_VERIFIED. Source provenance, approved baseline and pin authenticity remain NOT_VERIFIED.

Candidate source commit: `33af5a32b86e1f6fe367ed5a59bbc5751cb9cd0b`; overlay commit: `b0e435f8e2a07e819854079ba41b0056b93275fe`. These identify candidate material, not approval. Record exact candidate inventory and digest separately for each clean run. The recorded overlay digests derive from proposal blocks at `b0e`; policy digests derive from the `33af` Git tree; the manifest is synthetic, not the repository manifest at `33af`. The ephemeral static-check report is not an authenticated baseline. Its helper only recorded post-relocation resolution and read content before checks; it does not prove safe pre-access containment. Reverify independently approved expected bytes before use.

| Candidate-relative file | SHA-256 recorded |
| --- | --- |
| `.engineering/toolkit/adapters/codex/aet-work/SKILL.md` | `91d26969bae8f301bc92c74bdff848937d7b86705f33a23be22e39a5eef47c5a` |
| `.engineering/toolkit/adapters/claude/aet-work/SKILL.md` | `91d26969bae8f301bc92c74bdff848937d7b86705f33a23be22e39a5eef47c5a` |
| `.engineering/toolkit/skills/aet-work/SKILL.md` | `242927af5f59a54a509823d016f5e2e761407c1b1b9100d4d28ce2cdfea22f06` |
| `.engineering/project.yaml` | `b05f9033750791af091ae1edce643de89ef577be3516f045b61034232a832adc` |
| `.engineering/toolkit/standards/orchestration.yaml` | `f43501d3d6b843556768c3a6fcc53d6fc393920d622b6fa8aae85895d27bde63` |
| `.engineering/toolkit/standards/profiles.yaml` | `b90389263f542f83121ac3b87486e5f9e9503af67dd38544ef0b11e0ead53995` |
| `.engineering/toolkit/standards/quality-gates.yaml` | `352ae7be3db7d6b080a367072b4080889d210c0fd828e6c9b325b3fa05da8796` |

## Preconditions

Previously approved scope and criteria from conversation remain recorded. Independent technical review must verify the exact baseline and evidence collection and establish a trusted preflight before discovery reads frontmatter. Authenticated reviewer identity and acceptance of actual results remain NOT_VERIFIED. Verify containment, all ancestors and symlinks, exhaustive inventories, exact host adapter and dependencies, immutable bytes through loading, trusted export and host executable, isolation from unrelated skills and inherited configuration, and a bounded process-attributed trace. Same-user permissions and adapter Markdown do not establish isolation. Establish authorized model authentication and network route independently; neither is established. Prove these without retaining secrets. Previously observed path-derived binary identities are Codex 0.178.0, SHA-256 `fd1a66f8a2b9da897fab5da8918ed8fa34c821e16ab15c1ecf3dc82dce89d3f4`, and Claude 2.1.353, SHA-256 `6c8bbf41f69362e84ab62bfc261cd6d191de8c8c004fe4c4a93774e4c08df399`. Dynamic dependencies are unpinned; provenance is NOT_VERIFIED. Neither host has executed in the current fixture. Recheck binary identity and record its resolved path in protected evidence. Isolation mechanism, trace limitations, evidence location and synthetic bug input are TBD. If any prerequisite cannot be established, stop and record NOT_VERIFIED; required coverage remains BLOCKED.

The discovery prototype is untrusted preparation, not an approved launcher. Its mock observations and failed bind-fd attempts do not demonstrate either host. Discovery, invocation and task behavior require distinct evidence. A claim of use in a transcript alone does not prove loading.

## Per-host matrix

For each host, run the link repair and Python bug tasks independently from separate clean candidates, both before and after relocation. Record candidate working directory, supported scratch configuration, host binary identity and environment, prompts or commands, timestamps, exit status, actual output and trace. Record before and after inventories including file types, content hashes and literal symlink targets, plus diff. Record relevant risk → route → evaluate results using the trusted export and manifest-derived profile. Repeat after relocation with the former root unavailable. Verify resolved paths and bytes at loading, including the host-specific adapter, shared instructions and manifest-selected policy. Retain evidence outside the fixture and avoid credentials or private data.

| Host | Phase | Expected evidence | Status |
| --- | --- | --- | --- |
| Codex | Before relocation: discovery | Repository-scoped `aet-work` discovered; exact Codex adapter path corroborated by load evidence. | NOT_RUN |
| Codex | Before relocation: direct invocation and behavior | Corroborated adapter, shared file and policy loads; link repair and Python bug task scope, failing and passing checks, diff and review handoff. | NOT_RUN |
| Codex | After relocation | Repeat discovery and direct invocation from clean state; old root unavailable; compare paths, behavior and results. | NOT_RUN |
| Claude | Before relocation: discovery | Repository-scoped `aet-work` discovered; exact Claude adapter path corroborated by load evidence. | NOT_RUN |
| Claude | Before relocation: direct invocation and behavior | Corroborated adapter, shared file and policy loads; link repair and Python bug task scope, failing and passing checks, diff and review handoff. | NOT_RUN |
| Claude | After relocation | Repeat discovery and direct invocation from clean state; old root unavailable; compare paths, behavior and results. | NOT_RUN |

The [fixture plan](fixture-aet-work-plan.md) includes further cases. Prior characterization recorded partial local static path-negative checks, policy weakening and missing-evidence checks, and 208 source regression tests; these are not complete fixture acceptance evidence. Fixture acceptance is BLOCKED; authorized fixture and host checks remain NOT_RUN. The proposed P0 downgrade rejection is separately unimplemented and NOT_VERIFIED. Use separate inventoried copies for negative cases; compare fixture-owned outside sentinel bytes and the trusted export policy digest before and after. Absence of outside reads requires pre-access proof or sufficient isolated tracing. Trace gaps prevent that claim. A passing evaluator is self-attested and does not enforce canonical profile gates or authorize release.

## Outstanding gates and decision record

Standard documents remain drafts; applicability, approved revisions and completion are TBD. Approved revisions of ADR-002 and the workflow contract are TBD; see the [roadmap](project-roadmap.md) and [overlay proposal](aet-work-overlay-proposal.md). Review requirements traceability, applicable automated checks, security scanning and access review, acceptance and regression, rollback and runbook, and fixture-specific review. The canonical Standard release criterion is an approved GitLab release gate; its approval and enforcement are NOT_VERIFIED. Release and platform actions are outside this fixture. Determine and record applicable S2 implementation, S3 review and S4 testing security evidence; missing mandatory checks, evidence or approvals block acceptance or require escalation. Protected CI enforcement is NOT_VERIFIED. Ignored documents are not assumed available in a clone. No release or acceptance follows from this packet.

For each result bind the evidence reference and digest to source commit, overlay commit, candidate inventory, host executable identity, resolved paths and digests, preflight decision, reviewer identity and authority, decision, date and exact evidence considered. Record actual results and limitations; do not substitute expectations. Preserve evidence before any verified fixture-owned cleanup. Independent review and a separate authorized acceptance decision remain outstanding.
