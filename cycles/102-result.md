# Cycle 102 result — claim audits, fixes, new-site research

**Window:** ~20:10Z → 22:45Z cutoff (cycle ran past cutoff; wrap-up absorbed the tail).

## What was done

### Claim-support audit (harness: `tools/claim_audit.py`)
- Extracted **122 claims across 19 pages** (site, hvac-fl, roofing-fl).
- **75 audited** by the sidekick (thinking-on, 16k tokens after the 8k reasoning-exhaustion fix): **37 SUPPORTED**, 38 needing fixes.
- Verdicts enforced deterministically: a claim is SUPPORTED only if its quote is an exact whitespace-normalized substring of the saved official source.

### Claim fixes (`tools/apply_fixes.py`)
- 12 page-level fix jobs queued (sidekick returns corrected `<li>`/`<p>` markup per claim).
- **8 applied and verified** (quote verbatim in saved source, href set unchanged, html-validate clean):
  - site/index (2 claims), hvac-fl/index, hvac-fl/permits, hvac-fl/red-flags,
  - roofing-fl/index (3), roofing-fl/process (5, incl. one `<p>`-level claim), roofing-fl/red-flags (3), roofing-fl/verify-license (4).
- **4 failed → rework pending** (no time to re-queue before hard stop):
  - roofing-fl/sources-faq (quote not verbatim in source),
  - site/checklist, site/permits, site/process (block not located / quote mismatch).
- `site/verify-license.html` TSBPE license-types dedup (4× repeated sentence) spliced and verified.

### New-site research (decision-104)
- Slate: **electrical-pa, contractor-tx, plumbing-nc** (local-only licensing verified; electrical-tx / hvac-tx / landscaping-nc rejected — state boards exist).
- **20 official sources saved** (each with `.url` + verbatim text): electrical-pa 7, contractor-tx 6 (incl. 611 KB Houston OBO PDF), plumbing-nc 7 (incl. resolving license-search page).
- **288 facts extracted and quote-verified** (`tools/facts_check.py` + `accept_facts.py`), 0 rejected: electrical-pa 78, contractor-tx 99, plumbing-nc 111.
- **6 electrical-pa page drafts** generated from verified facts only (artifacts in `jobs2/drafts/`, not shipped).
- Scaffolds: `sites/{electrical-pa,contractor-tx,plumbing-nc}/` with style.css + unverified.json.

### Harness work
- `tools/delegate_pool.py`: `DELEGATE_JOBS_DIR` for a second queue (jobs2) → two daemons, pool 4 + 2, shared ledger.
- `tools/facts_check.py`: `repair_array()` — deterministic repair of sidekick JSON with dropped `{` braces.
- `tools/apply_fixes.py`: `<li>`/`<p>`-level splice with html-validate + href-set + verbatim-quote gates; applied-jids registry.
- `tools/claim_audit.py`: extract now merges prior verdicts (keyed by page + normalized text).
- `tools/source_text.py`, `tools/sweep_meta.py` (fixed: per-page canonical prefix, insert-after-viewport), `tools/gen_draft_briefs.py`.

## Gate status
- check_all: 0 HTML errors, 0 broken links on all 20 pages of the 3 existing sites.
- claims_supported_pct: site 18.4%, hvac-fl 27.3%, roofing-fl 47.5% — **below the 100% push gate** (re-audit of fixed pages pending). **No push this cycle.**

## Sidekick stats (cumulative run-3)
- 62 jobs dropped, 55 done OK, 10 errors (all the 8k-token reasoning-exhaustion bug, fixed at 16k).
- Busy-time **87% of wall** (target ≥60%). POOL_N=4 primary + 2 secondary.