# Code Review standard v1

The section structure, common metadata and detailed rules are approved. Applicability follows project scope, profile and governance; this contract does not add a new required artifact. Preserve existing documents, requirement IDs and evidence.

Cover the topics listed in `standards/code-review-v1.json` in the project's existing PR/MR format; a separate Markdown document is optional and exact headings are not required in PR/MR fields. When using the optional Markdown template and validator, use those headings in order. Each section needs visible content, `TBD`, or `Not applicable — reason`, subject to human review. Use known information only.

Run `python3 -m playbook validate-artifact --artifact code-review --standard-version 1 --profile <profile> --path <document>`. For optional Markdown use, this checks section structure only. It does not verify linked evidence, semantic quality, identity, approval, or release readiness. Validation is not approval.

Approved detail rules are recorded in `toolkit-docs/proposals/supporting-document-detail-rules.md` in the source repository. Finding ID, severity, location and resolution/evidence are recommended PR/MR fields; no standalone file or finding table is required.
