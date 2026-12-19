# Cycle 007 — plan

- **Action:** IMPROVE | **Target:** site 1 (plumbing-tx) — backlog item imp-hire-checklist
- **Method:** delegate checklist.html (vanilla JS checkbox list, localStorage persistence,
  print button, @media print styling) with 6 items each tied to an already-saved official
  source (TSBPE license search + complaint filing, TX AG written-bid guidance, TDI scam
  signs, Dallas + Houston permit/inspection pages). Orchestrator adds the nav link to all
  pages (mechanical). No new claims -> unverified stays 0.
- **Expected measurable delta:** pages 6 -> 7; html_validation_errors 0; broken_links 0
  (nav link resolves); overflow_390 []; cited_official_sources >= 11 (reuses saved URLs);
  unverified 0. Verifiable from cycles/007-after.json + git diff.
- **Why this beats alternatives:** imp-a11y/imp-plain-language are polish passes with
  fuzzy deltas; imp-license-classes/imp-renewal-ce need new source fetching (TSBPE pages
  are JS-rendered, risky); the checklist is the highest-user-value item with a crisp
  verifiable delta and zero new sourcing risk.
- **Rollback:** git revert (single page + nav lines).
