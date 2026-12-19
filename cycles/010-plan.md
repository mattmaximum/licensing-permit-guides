# Cycle 010 — plan

- **Action:** EXPLORE | **Target:** roofing-fl (research + scaffold; build in cycles 011-012)
- **Why roofing-fl:** highest demand candidate (D=5) remaining; run 1 gated it on JS-heavy
  sources, but the hvac-fl playbook proved Florida contractor licensing is fully documented
  on readable DBPR pages (ch. 489 + certified/registered classifications). Roofing is a
  certified-contractor classification under the same chapter, so most hvac-fl sources
  transfer; only roofing-specific classification + one county permit page need fetching.
- **Scope (this cycle):** SearXNG search -> fetch -> save roofing-specific official sources;
  reuse general hvac-fl sources that apply (construction-industry, ch. 489, FL AG, FDACS);
  write research/decision-010.md; scaffold sites/roofing-fl (own git repo, shared style.css,
  6-page template). Build pages in 011/012, serve on 8019.
- **Expected measurable delta:** >= 2 new roofing-specific sources saved in research/sources/
  (fetchable, 200); decision-010.md scores the candidate; sites/roofing-fl scaffold repo
  exists with template pages; git commits in both repos.
- **Risk:** DBPR roofing page may be JS-rendered (like run 1 found) -> fall back to the
  saved ch. 489 statute + construction-industry page (proven readable in cycle 004).
