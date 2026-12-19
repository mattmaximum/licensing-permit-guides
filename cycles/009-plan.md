# Cycle 009 — plan

- **Action:** IMPROVE | **Target:** imp-shared-css — extract shared CSS now that 2 sites exist
- **Method:** canonical source of truth at WORKDIR/shared/style.css (identical to both
  sites' assets/style.css, verified by diff); shared/README.md documents the sync
  procedure (sites are independent git repos served independently, so each keeps its own
  served copy; shared/ is the canonical origin). Small orchestrator-side files, no
  delegation (nothing large to generate).
- **Expected measurable delta:** shared/style.css + shared/README.md exist and match both
  sites byte-for-byte (diff exit 0); git diff shows the 2 new files; check_all unaffected
  (shared/ is outside served dirs).
- **Why this beats alternatives:** imp-plain-language is a fuzzy-delta copy edit;
  imp-license-classes/imp-renewal-ce need risky JS-rendered TSBPE sources; imp-city-permits
  reuses already-used sources. imp-shared-css has a crisp verifiable delta (byte-equality)
  and unlocks the 3-improve-since-explore rule for EXPLORE #2 (roofing-fl).
- **Rollback:** delete shared/ (git revert).
