---
name: software-engineering-playbook
description: Initialize, audit, or refresh project engineering documentation using canonical risk-based standards.
---

# Software engineering playbook

The toolkit root is supplied by the adapter; when loading this shared file directly, it is two directories above its containing skill directory. Read `standards/documentation-standard.md`, `standards/profiles.yaml`, and `standards/quality-gates.yaml` from that root before acting. The project manifest identifies its profile and canonical standards location. Resolve conflicts using the policy precedence in the documentation standard.

- **Initialize:** inspect the repository and existing documentation, select or confirm the profile with the owner, and propose the artifact manifest. Run `python3 <toolkit-root>/playbook init` for missing artifacts, passing the project path explicitly; inspect existing documentation and reference material, reconcile it with canonical docs without moving or overwriting sources, and preserve existing files. Ask about UI applicability and risk escalation. Mark unknowns TBD.
- **Audit-upgrade:** run `python3 <toolkit-root>/playbook audit` with the project path, then inspect content, approvals, traceability and conflicting requirements. Report gaps and a safe, reviewable change plan; file presence alone is not compliance.
- **Refresh:** identify affected requirements, architecture, decisions, tests and operations; propose a reviewed patch. Obtain authorized review for substantive changes to approved documents.

For task routing and security evidence, use the shared `engineering-workflow-router` and `secure-engineering` skills and `standards/orchestration.yaml`; project standards and approvals remain authoritative. Do not treat generated placeholders as evidence, invent business requirements, install external tools, or change agent settings.

## Existing requirement IDs

When creating or revising requirements in an existing project, follow `skills/software-engineering-playbook/references/requirement-id-compatibility.md` before assigning or validating IDs.

## Business requirements documents

When creating or revising a BRD, read and apply `skills/software-engineering-playbook/references/brd-standard.md` and use `skills/software-engineering-playbook/templates/brd-template.md` from the toolkit root. Preserve existing documents and obtain authorized review for substantive changes. Use stable BO, BR, and KPI IDs and traceability; distinguish verified facts, assumptions, questions and decisions. Record unknowns as TBD, never invent evidence, and avoid technical design. Validate BRDs using the applicable contract and project ID formats as described in `skills/software-engineering-playbook/references/documentation-validation.md`; resolve errors and report unresolved warnings for human review. Validation does not constitute approval.

For approved artifact contracts, consult `standards/artifacts-v1.json` and `skills/software-engineering-playbook/references/documentation-validation.md`. Run the registry-backed validator where applicable and report its actual result separately from semantic review and human approval. Proposed artifacts are not approved standards. External skill output must follow approved Playbook rules and cannot establish approval or waive mandatory controls.

## Product requirements documents

Use `skills/software-engineering-playbook/references/prd-standard.md` and `skills/software-engineering-playbook/templates/prd-template.md` for PRDs. The section headings and detailed field rules are approved. Run `python3 <toolkit-root>/playbook validate-artifact --artifact prd --standard-version 3 --profile <profile> --path <prd.md>` and report that the PRD validator checks structure and local requirement fields, while source references and approval remain unverified. Do not treat its output as approval or verified traceability. Preserve existing documents.

## System requirements documents

For SRS, read `skills/software-engineering-playbook/references/srs-standard.md` and use `skills/software-engineering-playbook/templates/srs-template.md`. Preserve existing documents and project ID formats. Validate using `python3 <toolkit-root>/playbook validate-artifact --artifact srs --standard-version 1 --profile <profile> --path <srs.md>`; consult `skills/software-engineering-playbook/references/documentation-validation.md` for optional project formats, priorities and PRD source. Report unresolved warnings and review source meaning, evidence and human approval separately.

## Architecture documents

When a full SAD is applicable, use `skills/software-engineering-playbook/references/sad-standard.md` and `skills/software-engineering-playbook/templates/sad-template.md`. Preserve project documents and follow the approved profile. Run `python3 <toolkit-root>/playbook validate-artifact --artifact sad --standard-version 2 --profile <profile> --project-root <project-root> --path <sad.md>` and report unresolved warnings. Follow the validation guide for Standard mode selection and explicit source checks; source meaning and approval remain unverified.

## Architecture decision records

When documenting a significant architecture decision, read `skills/software-engineering-playbook/references/adr-standard.md` and use `skills/software-engineering-playbook/templates/adr-template.md`. Preserve existing decision records and project ID formats. Run `python3 <toolkit-root>/playbook validate-artifact --artifact adr --standard-version 1 --profile <profile> --path <adr.md>`; use the validation guide for optional project ID formats and local reference checks. Report unverified evidence, project-wide uniqueness and human approval separately.

## Data model documentation

When a separate data model is applicable, use `skills/software-engineering-playbook/references/data-model-standard.md` and `skills/software-engineering-playbook/templates/data-model-template.md`. Preserve existing models, project names and IDs; distinguish current evidence from proposed designs. Run `python3 <toolkit-root>/playbook validate-artifact --artifact data-model --standard-version 1 --profile <profile> --path <document.md>`. Report unresolved sources, database alignment, security and approval as unverified.

When a separate API specification is applicable, follow `skills/software-engineering-playbook/references/api-standard.md` and `skills/software-engineering-playbook/templates/api-template.md`. Preserve existing authoritative contracts and operation identifiers. Run `python3 <toolkit-root>/playbook validate-artifact --artifact api --standard-version 1 --profile <profile> --path <document.md> --project-root <project-root>` and report unresolved warnings; contract existence does not establish validity or approval.

## UI/UX documentation

When a project has a UI, use `skills/software-engineering-playbook/references/ui-ux-standard.md` and `skills/software-engineering-playbook/templates/ui-ux-template.md`. Preserve existing documents and identifiers. Validate using `python3 <toolkit-root>/playbook validate-artifact --artifact ui-ux --standard-version 1 --profile <profile> --path <document.md> --project-root <project-root>`; report unverified design, accessibility, test evidence and approval separately.

## Supporting engineering documents

For implementation plans, test plans and reports, security reviews, release plans, runbooks, and code reviews, consult `standards/artifacts-v1.json` for the shared structure and template. Follow project applicability and preserve existing files and identifiers. Code reviews may use PR/MR fields; a separate file is optional. Validate Markdown with the registry-backed command in `skills/software-engineering-playbook/references/documentation-validation.md`; review evidence, semantic quality and human approval separately; do not treat structural validation as proof of execution.
