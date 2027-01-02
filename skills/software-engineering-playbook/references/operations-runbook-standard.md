# Operations Runbook standard v1

The section structure, common metadata and detailed rules are approved. Applicability follows project scope, profile and governance; this contract does not add a new required artifact. Preserve existing documents, requirement IDs and evidence.

Use the headings and order in `standards/operations-runbook-v1.json` and the shared `operations-runbook-template.md`. Each section needs visible content, `TBD`, or `Not applicable — reason`, subject to human review. Use known information only. Metadata uses Title, Version, Status, Owner and Date. Date is a real YYYY-MM-DD or TBD; Status is draft, in-review, approved, deprecated or TBD.

Run `python3 -m playbook validate-artifact --artifact operations-runbook --standard-version 1 --profile <profile> --path <document>`. This checks section structure, common metadata and the required table fields only. It does not verify linked evidence, semantic quality, identity, approval, or release readiness. Validation is not approval.

Approved detail rules are recorded in `toolkit-docs/proposals/supporting-document-detail-rules.md` in the source repository. The required section tables and columns are declared in the versioned contract; use TBD or a reasoned Not applicable when information is unavailable. A plan, claimed result or status is not evidence of execution, security approval or authorization.
