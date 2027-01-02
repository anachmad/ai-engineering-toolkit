# AI Engineering Toolkit usage guide

[Read this guide in Bahasa Indonesia](panduan-penggunaan.md).

This guide is for people setting up the Playbook in a project, preparing documentation, and checking the results. You can run the commands yourself or ask Codex or Claude Code to help.

Boxes marked `sh` contain commands for your **terminal**. Boxes marked `text` contain example requests you can copy into an **agent conversation**. Run commands from the **AI Engineering Toolkit** repository unless a step says otherwise, and replace the example paths with your project path.

The workflow is to set up a toolkit copy, generate drafts, fill in and review their contents, then run the audit and validation. The steps below explain each part.

## Before you start

You need Python **3.11 or newer**, a local copy of this toolkit repository, and Codex or Claude Code if you want an agent to help. Check your Python version:

```sh
python3 --version
```

If `python3` is older than 3.11, use a newer interpreter—such as `python3.11`—for every command in this guide. No third-party Python packages are required.

Choose a profile with the project owner:

| Profile | When to use it |
| --- | --- |
| `lean` | Small, lower-risk projects. |
| `standard` | Most projects; choose the `concise` or `full` architecture document (SAD) mode. |
| `business-critical` | Systems with high business, security, operational, or legal impact. |

Selecting a profile does not approve a release. See the [documentation standard](standards/documentation-standard.md) and [quality gates](standards/quality-gates.yaml) for the full expectations.

## 1. Set up a shared toolkit in the project

This setup places a project-owned copy of the toolkit in `.engineering/toolkit/`. Codex and Claude Code use the same standards from that copy.

To try it without changing your project, create a temporary directory. Run these commands from the toolkit repository:

```sh
mkdir -p /tmp/playbook-example
python3 -m playbook share --path /tmp/playbook-example
```

For your own project, replace `/tmp/playbook-example` with the path to the **existing** project directory. The command creates the toolkit copy and skill links under `.agents/skills/` and `.claude/skills/`. It stops if any destination already exists; inspect the existing content rather than automatically deleting or overwriting it. If copying stops partway through, inspect the reported paths before retrying.

The project copy captures the toolkit files as they are when `share` runs, including uncommitted local changes. If the team decides to use it, review and commit the copy and links with the project. The copy does not update automatically when the toolkit repository changes; its provenance hashes do not establish approval or release status.

## 2. Generate initial documentation

From the toolkit repository, use the new project-owned copy to initialize the Standard example:

```sh
python3 /tmp/playbook-example/.engineering/toolkit/playbook init \
  --path /tmp/playbook-example \
  --profile standard \
  --sad-mode concise \
  --name "Example Project"
```

Replace `concise` with `full` if the project owner chooses it. Lean uses the concise SAD and Business Critical uses the full SAD. Add `--ui` when initializing a project with a user interface. For a new project, omitting it records UI applicability as `unknown`; do not interpret it as `no`. For an existing project, omission preserves the manifest setting; use `set-ui` to review and apply changes.

Drafts are created under `docs/`; the project manifest is `.engineering/project.yaml`. The manifest records project choices such as the profile and standards location. For example, Standard generates a BRD (business requirements), PRD (product requirements), SRS (system requirements), Implementation Plan, Security Review, and Operations Runbook. Other documents apply only to particular profiles or project needs. `TBD` means information is **to be determined**; that initial content is a draft, not an established business requirement, test result, or approval.

`init` creates missing files and preserves existing ones. If an existing manifest conflicts with the requested profile, UI selection, or SAD mode, review the conflict before proceeding; do not force a replacement. For a project without a shared copy, you can run `python3 -m playbook init ...` directly from the toolkit repository, but the manifest will point to the standards in that checkout.

### If UI applicability is unknown

For a project whose manifest records UI as `unknown`, preview the proposed change:

```sh
python3 /tmp/playbook-example/.engineering/toolkit/playbook set-ui \
  --path /tmp/playbook-example --ui yes
```

The command displays the manifest hash and proposed changes without applying them. After the owner approves, run the same command again with `--apply --expected-sha256` followed by the displayed hash. If the manifest changes, run a new preview. An existing UI document is preserved; choosing `no` does not delete it.

### If the Standard SAD mode has not been selected

Use `set-sad-mode` to preview the choice. After approval, apply it with `--apply --expected-sha256` and the hash from the preview. Run `init` again to create a missing architecture draft, using the profile that matches the current manifest. This does not change an existing architecture document. Full examples are in the [README](README.md#select-the-sad-mode-for-an-existing-standard-project).

## 3. Store sources and fill in the documents

Store or link reference material, such as an existing BRD, PRD, decision record, or architecture document, through `docs/08-reference/` in accordance with project policy. Record the source and version when known; a source document does not automatically become canonical merely because it is stored there.

For an existing project, audit it and review its sources first. Preserve the project's established ID formats, such as `BR-01` or `F-A01`. Do not renumber IDs, infer relationships between requirements, or add unverified facts merely to make validation pass. Record uncertainty as `TBD` or an open question, and ask the owner to confirm proposed relationships.

You can ask an agent to help, for example:

```text
Use software-engineering-playbook to review the documents in docs/08-reference/.
Propose a mapping from the BRD and PRD to this project's canonical documents.
Preserve existing IDs, cite the source for each proposal, mark uncertain
information, and do not overwrite sources or invent business requirements.
```

When using this example request, make sure the agent can access the documents and toolkit. Review its proposals with the project owner, especially uncertain sources and relationships. An agent's proposed mapping is not owner approval; follow the project's approval process for substantive changes to approved documents.

## 4. Audit project completeness

Run the audit from the project-owned copy:

```sh
python3 /tmp/playbook-example/.engineering/toolkit/playbook audit \
  --path /tmp/playbook-example
```

The audit checks for expected artifacts and flags items for review; it does not prove that document contents are correct or evidence is valid. For a project without a manifest, run `python3 -m playbook audit --path /path/to/project --profile standard` from the toolkit repository. Exit code `1` indicates missing required files; `2` indicates an input, manifest, or configuration error.

## 5. Validate a document

For example, validate the Implementation Plan in the example project:

```sh
python3 /tmp/playbook-example/.engineering/toolkit/playbook validate-artifact \
  --artifact implementation-plan \
  --standard-version 1 \
  --profile standard \
  --path /tmp/playbook-example/docs/03-delivery/plan.md
```

See `standards/artifacts-v1.json` in the toolkit copy for available artifact names, versions, standards, and templates. You can also run `python3 -m playbook validate-artifact --help` from the toolkit repository.

The result is JSON:

- **FAIL**: a detected error, such as incorrect structure or a missing required field; exit code `1`.
- **WARN**: an item needs attention, such as `TBD` or an unverified review or evidence. The exit code may be `0`; this is **not** approval.
- **PASS**: the deterministic checks that ran produced no findings. This does not replace content review or human approval.
- Exit code `2` means a command, source, version, or configuration could not be used; read the error message.

The fields `semantic_review: NOT_RUN`, `human_approval: NOT_VERIFIED`, and `release_authorized: false` describe the result's limits. Select the Standard SAD mode first; if it is not selected, structural validation is reported as `NOT_RUN` and requires review.

### Check BRD and PRD relationships

PRD v3 can check ID presence against the canonical requirements table in an **explicitly selected** BRD using `--brd-source`. SRS v1 can check IDs in a PRD Product Requirements table using `--prd-source`. If the project has an established ID format, select and provide the appropriate `--id-formats` configuration. These checks do not automatically map requirements or establish source authority, correct relationships, completeness, or approval. An existing source with different structure needs a reviewed adaptation; do not overwrite it.

Parameter examples, ID formats, and checking limits are described in the [technical validation guide](skills/software-engineering-playbook/references/documentation-validation.md).

## 6. Use it from Codex or Claude Code

Open a terminal in the project where you ran `share`, then start Codex or Claude Code as usual. If a session was already running when the skill was added, start a new session so the host can discover the project skill. If the host requests file access or command permissions, review what it asks for.

Example request:

```text
Use software-engineering-playbook to audit this project against the Standard
profile. Show missing files, documents needing review, and the validation
results you actually ran. Do not change existing files.
```

You can also ask an agent to initialize missing drafts or propose documentation changes. When reviewing the result, check whether it used the project standards, preserved existing sources, and stated what remains unverified. A skill link or an `enabled` setting alone does not prove that an external skill is installed or has run successfully.

## 7. Human review and decisions

Review drafts, validator results, requirement relationships, test results, risks, and required approvals with the authorized owner. `TBD`, planned results, file presence, or an `approved` status written in a document do not by themselves prove approval or execution.

For workflow routing and security evidence evaluation, see the [Phase 2 guide](toolkit-docs/phase-2-orchestration.md). The toolkit does not automatically install or run external toolkits, install CI enforcement, or authorize production deployment.
