# Cycle 012 — plan

- **Action:** EXPLORE (continuation, final build cycle) | **Target:** sites/roofing-fl pages
  4-6 (index, red-flags, sources-faq) + serve on 8019 + FULL check (links enabled)
- **Method:** 3 bounded delegations to qwen38-27b; red-flags uses the saved FL AG
  (myfloridalegal.com) + FDACS scam pages; index summarizes with links only; sources-faq
  lists every cited source. Orchestrator checks outputs, applies, runs full check_all,
  starts http.server 8019, commits both repos.
- **Expected measurable delta:** roofing-fl pages 3 -> 6; FULL scorecard: cited >= 9 (all
  saved), unverified 0, val 0, broken_links 0 (internal nav resolves), overflow [];
  site live at http://192.168.88.99:8019/. EXPLORE #2 produces a fully built site (6 pages).
- **Why this beats alternatives:** completes the unlocked EXPLORE obligation with a second
  fully built site; remaining improve items are lower-value or risky-source.
- **Rollback:** git revert.
