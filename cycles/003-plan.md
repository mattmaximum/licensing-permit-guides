# Cycle 003 — plan

- **Action:** IMPROVE | **Target:** site1 / process.html (uv-site1-02, uv-site1-03) +
  sources-faq.html (uv-site1-09) — the last 3 unverified claims on site 1.
- **Method:** ground each claim in ALREADY-SAVED official sources (no new fetches needed):
  - uv-02 ("best practice... not a legal requirement") -> soften into TX-AG sourced
    advice about written bids/payment schedules (no legal-requirement claim).
  - uv-03 ("inspection rules not detailed...") -> sourced Dallas rough/final inspection
    scheduling rule + Houston "work requiring a permit is subject to inspection".
  - uv-09 ("varies by jurisdiction and scope of work") -> Austin "Do I Need A Permit?"
    tool + pointer to the sourced Permits-page metro programs.
- **Delegation:** 2 calls to qwen38-27b (one per page), thinking disabled.
- **Expected measurable delta (vs cycles/002-after.json):**
  - unverified_claims: 3 -> 0 (site 1 fully clean)
  - pages 6, html_validation_errors 0, broken_links 0, overflow_390 [] (unchanged)
  - cited_official_sources: 11 (unchanged — reuses already-cited URLs)
- **Why this beats alternatives:** clearing the last unverified claims is the
  highest-value IMPROVE left and unlocks the EXPLORE rule (all sites clean +
  3 improve cycles since last explore).
- **Rollback:** git revert of the cycle commit on regression.
