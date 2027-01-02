# AI Engineering Toolkit

A shared set of engineering standards and documentation tools for teams working with **Codex** and **Claude Code**.

The toolkit helps you start a project's documentation, review an existing project's gaps, and keep decisions connected to requirements and evidence. It is an early foundation: the documentation playbook, scaffolder, local workflow router, and security evidence evaluator are available now. Third-party toolkit installation and CI enforcement are not implemented.

## Why this exists

AI coding agents can help teams move quickly, but speed alone does not ensure that a project has clear requirements, recorded decisions, appropriate tests, or a safe way to operate and release it. Different agents can also receive different instructions, leaving teams with inconsistent documentation and duplicated standards.

This toolkit gives both agents one canonical set of engineering standards. It also recognizes that projects have different levels of risk: a small internal experiment should not need the same documentation as a business-critical service. The goal is to make the important work visible and reviewable without filling a repository with invented requirements or empty approvals.

New to the toolkit? Follow the step-by-step usage guide in [English](usage-guide.md) or [Bahasa Indonesia](panduan-penggunaan.md), from project setup through document validation and review.

## What you can do today

- **Initialize** a project with a manifest, agent instructions, and draft documentation appropriate to its risk profile.
- **Audit** an existing project for missing artifacts and use the playbook to review its content, approvals, and evidence.
- **Refresh** documentation with an agent after requirements or architecture change, using a reviewed patch.
- **Share one standard** between Codex and Claude Code through the same playbook and policy files.

The scaffolder creates missing files and preserves existing files. Generated documents contain `TBD` prompts: your team supplies the actual requirements, decisions, approvals, and evidence. A generated file or a successful presence check does not mean a project is compliant or ready to release.

## Documentation standards

The BRD and PRD have shared standards, templates, and validators. A PRD can also be checked against the IDs in an explicitly selected BRD. Existing project ID formats can be configured; a matching ID does not verify that the relationship is correct or approved. See the [validation guide](skills/software-engineering-playbook/references/documentation-validation.md).

The SRS has an approved 16-section structure, [template](skills/software-engineering-playbook/templates/srs-template.md), and validator for local requirement fields. The [approved field rules](toolkit-docs/proposals/srs-requirement-fields.md) preserve existing project ID and priority conventions when configured. SRS validation can check referenced IDs in one selected PRD; human review remains necessary.

SAD v2 supports a concise eight-section document for Lean, a full 18-section document for Business Critical, and an owner-selected option for Standard. For Standard, record `"sad_mode": "concise"` or `"sad_mode": "full"` in `.engineering/project.yaml`. When validating, provide `--project-root` so the tool can read that choice and check supported local references. An unselected Standard mode requires review. A matching file or ID does not prove that its meaning, evidence, or approval is valid. See the [validation guide](skills/software-engineering-playbook/references/documentation-validation.md) for commands and limitations. The approved [ADR standard](skills/software-engineering-playbook/references/adr-standard.md) and [template](skills/software-engineering-playbook/templates/adr-template.md) support individual architecture decisions; its validator checks structure and local metadata. An optional [Data Model Specification](skills/software-engineering-playbook/references/data-model-standard.md) has a template and local structure/reference validator; it does not inspect a database. Existing documents are not automatically migrated.

The registry also covers API specifications, UI/UX, implementation plans, test plans and reports, code reviews, security reviews, release plans, and operations runbooks. Applicability depends on the project and profile; Code Review can use existing PR/MR fields. See the [artifact registry](standards/artifacts-v1.json) for each standard, template, and version.

## Choose a profile

| Profile | When to consider it | What it adds |
| --- | --- | --- |
| **Lean** | Small, lower-risk work | Concise requirements, architecture, verification, and run instructions. |
| **Standard** | Most projects; the proposed default | Separate requirements documents, architecture decisions, traceability, security review, and operational guidance. |
| **Business Critical** | Projects with high business, safety, legal, security, or outage impact | Additional approval, threat-model, access-control, and recovery documentation. |

Choose the profile with the project owner. Sensitive data, financial integrity, operational safety, legal obligations, and outage impact may require a higher profile. A complex user interface alone does not make a project Business Critical. See the [documentation standard](standards/documentation-standard.md) and [quality gates](standards/quality-gates.yaml) for the full expectations.

## Get started

You need **Python 3.11 or newer** and a local copy of this repository. No third-party Python packages are required.

```sh
git clone git@github.com:anachmad/ai-engineering-toolkit.git
cd ai-engineering-toolkit
python3 --version
```

If `python3 --version` reports a version older than 3.11, check whether a newer
interpreter is already available with `python3.11 --version` or
`python3.12 --version`. Use that interpreter for every command below; for example:

```sh
python3.11 -m playbook init --path /path/to/my-project --profile standard --name "My Project"
```

If no Python 3.11 or newer interpreter is available, install one using the
supported method for your operating system or ask your system administrator.
Keep the system's existing `python3` intact; operating-system tools may need it.

Run the commands below from the toolkit directory. Replace the example paths and names with your own. The project path can point to a new directory or an existing project; existing files will be preserved.

### 1. Generate project documentation

For a small, lower-risk project:

```sh
python3 -m playbook init \
  --path /tmp/my-lean-project \
  --profile lean \
  --name "My Lean Project"
```

For a Standard project:

```sh
python3 -m playbook init \
  --path /tmp/my-standard-project \
  --profile standard \
  --sad-mode concise \
  --name "My Standard Project"
```

For Standard, choose `--sad-mode concise` or `--sad-mode full` with the project owner. If omitted, initialization preserves existing architecture files and defers a missing architecture draft until a mode is selected. Lean uses the concise SAD template and Business Critical uses the full template.

Add `--ui` if the project has a user interface; this includes a UI/UX document. For a new project, omitting it records UI applicability as unknown and the audit asks for review. For an existing project, omission preserves the manifest setting; use `set-ui` to review and apply changes. Use `--profile business-critical` when that profile is appropriate.

The generated project includes a `.engineering/project.yaml` manifest, `AGENTS.md`, `CLAUDE.md`, and documents under `docs/`. The `docs/08-reference/` directory provides a home for supporting source material; keep authoritative requirements and architecture documents linked and clearly identified. Open the drafts with your team and replace the `TBD` prompts with information you have actually agreed upon. A manifest records the standards location; a shared-project setup uses a project-relative path, while a standalone toolkit uses an absolute path. Review it if the toolkit moves or the project is used on another machine.

Newly created implementation plans and operations runbooks use their canonical templates. Standard and Business Critical projects also receive the canonical Security Review template; Lean does not require it by default. Existing files are preserved. Test plans and reports can be created separately when needed; the existing `verification.md` is not automatically split.

### Select the SAD mode for an existing Standard project

Preview the project owner’s choice, then apply it using the manifest hash shown by the preview:

```sh
python3 -m playbook set-sad-mode --path /path/to/project --sad-mode concise
python3 -m playbook set-sad-mode --path /path/to/project --sad-mode concise --apply --expected-sha256 <hash-from-preview>
```

Choose `full` instead when appropriate. Run `init` again with the same profile to generate a missing architecture draft. The manifest update and initialization preserve existing architecture files; neither converts an existing document to another format.

### Update UI applicability

When a project was initialized with UI applicability unknown, preview a change first:

```sh
python3 -m playbook set-ui --path /path/to/project --ui yes
```

After reviewing the preview and authorizing the manifest change, repeat the command with `--apply --expected-sha256 <hash>` using the hash printed by the preview. A changed manifest requires a new preview. The command preserves an existing UI document. Selecting `no` does not delete an existing document. A failure during application can leave a newly created UI draft in place; review the project before retrying.

### 2. Audit a project

For a project initialized by the toolkit:

```sh
python3 -m playbook audit --path /tmp/my-standard-project
```

For an existing project without a manifest, provide the profile you want to assess:

```sh
python3 -m playbook audit --path /path/to/existing-project --profile standard
```

The command reports which expected files are present or missing and flags items that need human review. It does not modify the project. An audit exits with status `1` when required files are missing and `2` for an invalid manifest or another error. Inspect document content and evidence separately; file presence alone is not compliance.

### Validate a document

After filling in a draft, check its structure and applicable fields. For example:

```sh
python3 -m playbook validate-artifact \
  --artifact implementation-plan \
  --standard-version 1 \
  --profile standard \
  --path /tmp/my-standard-project/docs/03-delivery/plan.md
```

The JSON result is `FAIL` for detected errors and `WARN` for unresolved items such as `TBD` or unverified review. Exit code `0` can include `WARN`; it does not mean that the document is approved. Use the [validation guide](skills/software-engineering-playbook/references/documentation-validation.md) for supported artifacts, selected-source ID checks, and limitations. If Standard SAD mode is not selected, its structural check is reported as `NOT_RUN` and requires review.

### 3. Use the playbook with an agent

Start Codex or Claude Code **in this toolkit repository**. The repository contains project-local skill entry points for both hosts; no global agent configuration is required. If a session was already running when the skill was added, restart it.

Ask the agent to use the playbook and identify the project and profile. For example:

```text
Use the software-engineering-playbook to audit /path/to/my-project
against the Standard profile. Report gaps and a safe plan; don't edit files.
```

For a new project, ask it to initialize the project at a specific path and provide the selected profile and name. For an existing project, ask for an audit first. The playbook also supports proposing documentation updates after a change; substantive changes to approved documents need authorized review.

The repository includes local skill links for use here. For another project, link its `.agents/skills/software-engineering-playbook` (Codex) or `.claude/skills/software-engineering-playbook` (Claude Code) to the corresponding adapter directory in this toolkit. The link must point to the adapter directory itself; keep this toolkit checkout available at that path. Claude Code may require access to the toolkit directory when the project is elsewhere, for example `claude --add-dir /path/to/ai-engineering-toolkit`. The generated project instructions refer to the canonical standards, but the scaffolder does not install the playbook into other projects or configure either agent globally.

## Set up a shared project

A team can keep its own copy of the toolkit inside a project, so both agents use the same project-owned standards without depending on one developer's machine. From this toolkit checkout, run:

```sh
python3 -m playbook share --path /path/to/existing-project
```

The target directory must exist. This creates `.engineering/toolkit/` and relative links in `.agents/skills/` and `.claude/skills/`. Review and commit the toolkit copy and both links with the project. The command stops if any of those destinations already exists; it does not merge or overwrite existing content. If a copy fails partway through, inspect the reported paths before retrying.

The preflight also rejects existing project-level `aet-work`, `aet-docs`, `aet-route`, or `aet-sec` paths for either host. These names are reserved for planned aliases; this version does not create the aliases. If setup fails after writing starts, inspect the reported directories and links; cleanup is not automatic. Concurrent filesystem changes may still occur between checks.

For a new project, initialize it using the project-owned copy:

```sh
cd /path/to/existing-project
python3 .engineering/toolkit/playbook init --path . --profile standard --sad-mode concise --name "My Project"
python3 .engineering/toolkit/playbook audit --path .
```

The manifest created this way records a project-relative standards path, so the project can be moved or cloned. An existing manifest is preserved and is not automatically migrated. The project owns its toolkit copy: `provenance.json` records hashes of the copied files, including any uncommitted source changes. Review updates and commit them like any other project change; the hashes do not prove a release or approval. This command does not install third-party toolkits or automatically update copies. Relative skill links require filesystem symlink support; Windows and WSL have not been verified.

If both user-level and project-level skills have the same name, choose the project-local skill when the host offers a choice, so the project's checked-in standards apply. Claude Code may ask permission to access files or run commands.

## Security and workflow routing

Use the [Phase 2 guide](toolkit-docs/phase-2-orchestration.md) to classify risk, inspect configured skills, route a task, and evaluate recorded security evidence. The router does not run external skills; an enabled integration is not necessarily installed, compatible, or approved. Missing required evidence blocks the relevant evaluation.

## Verify the toolkit

Run the automated checks from the toolkit directory:

```sh
python3 -m unittest discover -s tests -v
```

The tests cover scaffolding, preservation of existing documents, profile and manifest validation, and both adapters' references to the shared playbook. Codex and Claude Code have also been exercised separately with disposable initialization and audit examples.

## Where to find things

| Location | Purpose |
| --- | --- |
| [`toolkit-docs/`](toolkit-docs/) | Toolkit architecture, governance, roadmap, proposals, and reviews. |
| [`standards/`](standards/) | Canonical profiles, documentation rules, quality gates, and document prompts. |
| [`skills/software-engineering-playbook/`](skills/software-engineering-playbook/) | Shared agent workflow for initialization, audit, and refresh. |
| [`adapters/`](adapters/) | Lightweight Claude Code and Codex entry points. |
| [`skills/software-engineering-playbook/templates/`](skills/software-engineering-playbook/templates/) | Canonical document templates used by the playbook and supported scaffolds. |
| [`templates/project/`](templates/project/) | Base project instructions and generic scaffold templates. |
| [`playbook/`](playbook/) | Python scaffolder and audit command. |
| [`tests/`](tests/) | Automated validation tests. |

Policy and manifest files use JSON-formatted YAML, so the scaffolder can validate them with Python's standard library. For design details and planned phases, see the [architecture notes](toolkit-docs/architecture.md) and [architecture and integration specification](toolkit-docs/specifications/AI_Engineering_Toolkit_Architecture_Integration_Spec_v1.md).

## Phase 3: read-only Manager preview

The first Manager slice inspects project-local path metadata and the existing skill registry. It does not install or run third-party tools. For an existing project, run:

```sh
python3 -B -m manager doctor --path /path/to/project --agent codex,claude --profile standard
python3 -B -m manager plan --path /path/to/project --agent codex,claude --profile standard
```

`doctor` reports host installation, invocation, hook trust, workflow testing, and compatibility as `NOT_VERIFIED` unless independently established; it does not actively probe hosts. `plan` exits 1 with `BLOCKED`: provider adapters, pinned versions, install effects, and approval have not yet been verified. Empty effect lists mean **unknown**, not that an installer has no effects. Both commands only inspect the selected project and the canonical registry; profile is a user-supplied choice, not read from the project manifest. The Manager currently runs from the toolkit checkout and is not included in `playbook share` snapshots. Install, lockfile creation, update, rollback, uninstall, and global scope are not implemented.

To inspect an existing project-local lockfile offline, run `python3 -B -m manager check-lock --path /path/to/project`. Add `--check-lock` to `plan` or `doctor` to include coverage for the selected agents. A valid format does not verify the source or authorize installation, so these lockfile checks currently report `BLOCKED` and exit 1. Without that option, the existing `plan` and `doctor` behavior is unchanged. See the [initial lockfile contract](toolkit-docs/proposals/phase-3-m2-lockfile-v1.md) for its format and limitations.

For an explicit local-only content comparison, run `python3 -B -m manager check-content --path /path/to/project --content candidate --expected-sha256 DIGEST`. To compare with a specific project lockfile entry instead, run `python3 -B -m manager check-locked-content --path /path/to/project --content candidate --provider gstack --agent codex`. A match does not establish the publisher, approval, or installation readiness. Both commands remain `BLOCKED` and exit 1.
