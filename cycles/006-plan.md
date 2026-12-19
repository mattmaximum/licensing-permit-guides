# Cycle 006 — plan

- **Action:** EXPLORE (continuation) | **Target:** sites/hvac-fl — build index.html,
  red-flags.html, sources-faq.html (pages 4-6), then full verification + serve on 8018.
- **Method:** 3 delegations to qwen38-27b (one per page), same sourced-facts discipline:
  index = overview + two questions (verify via DBPR by name/number; permits via local
  building dept, Orange County example); red-flags = FL AG + FDACS warnings; sources-faq =
  all 7 saved sources + 5 sourced FAQ entries.
- **Expected measurable delta:** pages 3 -> 6; FULL scorecard (links checked this time):
  broken_links 0, html_validation_errors 0, overflow_390 [], unverified 0, cited official
  sources all with saved copies; site served at http://192.168.88.99:8018/.
- **Why this beats alternatives:** completes the EXPLORE obligation (new fully built site,
  5+ pages) before any further IMPROVE work.
- **Rollback:** revert site-repo commit; stop the 8018 server.
