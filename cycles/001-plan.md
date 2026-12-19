# Cycle 001 — plan

- **Action:** IMPROVE
- **Target:** site1 / site/permits.html — backlog item uv-site1-01
  (unverified claim: "Every Texas city and county runs its own permit office
  and requirements differ by jurisdiction.")
- **Method:** Replace the flagged span with sourced content grounded in three
  newly fetched official sources saved under research/sources/:
  Houston Business Portal permits page, Dallas Permitting & Inspections page,
  San Antonio plumbing permit application PDF. Add a new section
  "Permit programs in other major Texas metros" with visible links.
- **Delegation:** qwen38-27b via tools/delegate.py (thinking disabled),
  prompt at tmp/cycle001_permits.prompt, output tmp/cycle001_permits.out.html.
- **Expected measurable delta (vs cycles/000-baseline.json):**
  - unverified_claims: 9 -> 8
  - cited_official_sources: 6 -> 9
  - pages: 6 (unchanged), html_validation_errors: 0 (unchanged)
  - broken_links: 0 (unchanged), overflow_390: [] (unchanged)
- **Why this beats alternatives:** highest-priority open backlog item; it
  converts an unsourced generalization into sourced, linked content and adds
  three official sources in one bounded cycle. City pages were verified
  fetchable (200) before delegating.
- **Rollback:** git revert of the cycle commit if verification regresses.
