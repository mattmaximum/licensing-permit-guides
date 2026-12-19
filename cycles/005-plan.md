# Cycle 005 — plan

- **Action:** EXPLORE (continuation) | **Target:** sites/hvac-fl — build pages
  verify-license.html, permits.html, process.html (first 3 of the 6-page set).
- **Method:** 3 delegations to qwen38-27b (one bounded task each, thinking disabled),
  every fact tied to a saved official source with visible link:
  - verify-license: Ch. 489 framework (flsenate), certified vs registered (DBPR
    construction-industry), Registered A/C Contractor application requirements
    (CheckListDetail), Certified A/C Contractor portal page, verification by name/number,
    DBPR (850) 487-1395.
  - permits: Orange County mechanical permit facts (owner-builder disclosure, notice of
    commencement w/o dollar figure, required info, change-out/ductwork).
  - process: 5 sourced steps (verify -> 3 written estimates -> ask local building dept
    -> permit/owner-builder -> research before signing/deposit).
- **Expected measurable delta:** sites/hvac-fl pages 0 -> 3; site repo commit;
  partial scorecard via tools/check_all --skip-links (html_validation_errors 0,
  overflow_390 []); site 1 untouched.
- **Why this beats alternatives:** EXPLORE must produce a fully built site; pages are the
  critical path; red-flags/index/sources-faq follow in cycle 006 with the full check.
- **Rollback:** git revert site repo commit.
