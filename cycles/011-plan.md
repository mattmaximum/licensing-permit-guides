# Cycle 011 — plan

- **Action:** EXPLORE (continuation) | **Target:** sites/roofing-fl pages 1-3
  (verify-license, permits, process)
- **Method:** 3 bounded delegations to qwen38-27b (one page each, explicit sources,
  roofing-fl template: header "Florida Roofing Licensing & Permit Guide", 6-link nav,
  footer disclaimer, December 2026). All facts from sources saved in cycle 010 +
  reused hvac-fl general-contractor sources. Orchestrator checks each output
  (structure, allowed URLs only, no $ amounts, no business names, no scripts, no flags),
  applies, runs partial check_all (--skip-links, 3/6 pages), commits both repos.
- **Expected measurable delta:** roofing-fl pages 0 -> 3; partial scorecard:
  cited_official_sources >= 5 (all saved), unverified 0, html_validation_errors 0,
  overflow_390 []. Verifiable from cycles/011-after-partial.json + git diff.
- **Why this beats alternatives:** backlog improve items are exhausted of high-value
  crisp-delta options (license-classes/renewal need risky JS-rendered TSBPE sources);
  roofing-fl is the unlocked EXPLORE with the highest demand score and a proven playbook.
- **Rollback:** git revert in sites/roofing-fl.
