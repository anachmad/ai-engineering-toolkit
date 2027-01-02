# Supporting document structures: implementation evidence

Status: draft. The owner approved the seven structures and common rules; detailed artifact-specific rules in `toolkit-docs/proposals/supporting-document-detail-rules.md` were subsequently approved by the owner and implemented.

The registry contains version 1 contracts, shared references, templates and placeholder examples for Implementation Plan, Test Plan, Test Report, Code Review, Security Review, Release Plan and Operations Runbook. Code Review can remain in PR/MR fields; validation of a Markdown review is optional and does not inspect the host PR/MR. Existing profile applicability and project scaffolding are unchanged.

The validator checks ordered headings, visible content, the common five-field metadata table where applicable, status, date, and an explained `Not applicable`. It uses the existing Markdown and API/UI shared validation code. It also checks the declared detailed tables and test-report result/date formats. It does not verify semantic quality, IDs across documents, evidence, identity, human approval, lifecycle gates or release readiness. The registry records the approved scope; Code Review uses recommended finding fields without requiring a Markdown findings table.

Evidence:

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q`: 155 tests passed.
- `python3 -m unittest tests.test_supporting_documents -v`: eight tests passed, covering all seven templates, detailed tables and result/date fields, negative Markdown and metadata cases, and a copied project toolkit across three profiles.
- Draft content remains TBD and validates with WARN. No business claims or execution evidence were invented.

Remaining work: decide separately whether to update existing scaffold templates or generate additional documents; review real host behavior and project traceability before claiming broader enforcement.
