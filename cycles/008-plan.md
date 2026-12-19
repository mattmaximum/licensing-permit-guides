# Cycle 008 — plan

- **Action:** IMPROVE | **Target:** imp-a11y — accessibility pass on BOTH sites
  (site1 7 pages, hvac-fl 6 pages).
- **Method:** mechanical audits via script (not delegation — fixes are small patches):
  1. heading order (no skipped levels) on every page;
  2. <img> alt-text coverage;
  3. WCAG contrast of every color pair used in assets/style.css (text/bg, links, callout,
     footer, nav); fix pairs below 4.5:1 (3:1 for large text);
  4. visible :focus / :focus-visible styles;
  5. tap-target sizes for interactive elements (checkboxes already 24px on checklist).
  Shared style.css fixed once, copied to both sites (they are independent copies).
- **Expected measurable delta:** audit file cycles/008-a11y-audit.md lists findings+fixes;
  git diff shows a11y changes in style.css and/or pages; check_all on both sites still
  0 validation errors / 0 broken links / no overflow; unverified stays 0.
- **Why this beats alternatives:** imp-shared-css is maintenance-only; imp-license-classes/
  imp-renewal-ce need risky JS-rendered TSBPE sources; a11y improves both live sites with
  a crisp verifiable delta. After this, improve_since_last_explore=2; one more improve
  (cycle 009, imp-shared-css) unlocks EXPLORE #2 (roofing-fl, reusing the hvac-fl source
  playbook).
- **Rollback:** git revert.
