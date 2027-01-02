# Supporting document structures implementation plan

**Goal:** Implement the seven user-approved structures and common rules, preserving existing project workflows.

**Architecture:** Add versioned registry contracts, templates and examples for the six Markdown document types and a reusable PR/MR review template. Reuse the existing shared Markdown validation behavior for structure and metadata; Code Review checks its approved headings only when explicitly validated as Markdown. Detailed artifact-specific fields remain pending owner review. Existing scaffold and project documents are preserved.

**Tech stack:** Python standard library, JSON, Markdown, unittest.

**Scope:** `toolkit-docs/proposals/remaining-documentation-standards-review.md`; user approved structures and shared rules, but per-artifact detailed fields remain pending.

1. Add failing table-driven tests for registered structure, missing/out-of-order sections, required metadata, invalid date/status, unknowns, approval boundaries, and legacy workflows.
2. Extend the existing registry and shared validator; add contracts, canonical references, templates and examples. Never assert semantic review, evidence or approval.
3. Document PR/MR Code Review use and optional applicability. Do not change profiles or overwrite scaffold documents.
4. Exercise all artifact templates and invalid cases; run the full test suite and review the changes. Do not commit without a request.
