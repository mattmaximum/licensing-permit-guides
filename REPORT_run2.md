# Run 2 — Final Report: Licensing & Permit Guide Sites

**Workdir:** /home/hermes/overnight-licensing-site
**Run window:** started 2026-12-19T14:33:00Z (epoch 1797690780) · wrap-up at elapsed 2h40m+ · report posted in the 2h50m–3h10m window
**Outcome:** COMPLETE (14 cycles + wrap-up), with one disclosed runtime anomaly (see "What went wrong")

## Outcome summary

Three plain-HTML licensing/permit guide sites are built, served on the LAN, and pass the
consolidated scorecard (`tools/check_all`): zero unverified claims, zero HTML validation
errors, zero broken links, every cited official source has a saved local copy.

| Site | Audience | URL | Pages | Cited official sources | Unverified | Val errors | Broken links |
|---|---|---|---|---|---|---|---|
| plumbing-tx (run 1 site, improved) | Texas | http://192.168.88.99:8017/ | 7 | 11 | 0 (baseline 9) | 0 | 0/81 |
| hvac-fl (new, run 2) | Florida | http://192.168.88.99:8018/ | 6 | 7 | 0 | 0 | 0/60 |
| roofing-fl (new, run 2) | Florida | http://192.168.88.99:8019/ | 6 | 11 | 0 | 0 | 0/67 |

All servers bound 0.0.0.0, verified HTTP 200 on index.html at wrap-up. Sites are
informational only: footer disclaimer on every page, no business names, no fee/price
claims, no legal advice.

## Actual elapsed time (honest accounting)

- started_at 1797690780; last cycle (014) committed at elapsed 2h25m39s; wrap-up began at
  elapsed **2h40m20s** (epoch 1797700400), exactly at the cycle cutoff.
- The run was **truncated at elapsed 1h29m** by the runtime tool-iteration cap
  (`agent.max_turns: 150`), mid-cycle-013. The cap was removed on user instruction
  (`agent.max_turns: 0` = unlimited) and the loop resumed at 2h15m.
- Active cycling time ≈ 2h07m (1h29m + 38m); wall-clock elapsed at report time ≈ 2h51m
  including the interruption gap. The 2h heartbeat was posted late for the same reason
  (msg 1583889465200607273); the 1h heartbeat posted on time.

## Baseline vs final (site 1 / plumbing-tx)

- Baseline (cycles/000-baseline.json): 6 pages, cited 6, **unverified 9**, saved sources 19.
- Final (cycles/015-final-site1.json): 7 pages (+checklist.html), cited 11, **unverified 0**, val 0, broken 0, cited_without_saved_copy [].
- Extra metric from cycles 013–014: sentences >30 words reduced 12 → 7 (wording-only edits; href sets verified byte-identical).

## Cycles

| # | Type | Target | Delta / result |
|---|---|---|---|
| 001 | IMPROVE | site1 sources (Houston/Dallas/San Antonio) | unverified 9→8; Dallas 404→alt page, SA 403→PDF |
| 002 | IMPROVE | site1 red-flags.html (TX AG + TDI saves) | unverified 8→3 |
| 003 | IMPROVE | site1 last 3 claims | unverified 3→**0**; [S-*] label-leak rework |
| 004 | EXPLORE | hvac-fl research + scaffold | demand 5, buildability 3→4; wrong-agency source replaced with DBPR |
| 005 | EXPLORE | hvac-fl pages 1–3 | 3 delegations, attempt 1 |
| 006 | EXPLORE | hvac-fl pages 4–6 + serve :8018 | raw-& entity rework → val 0 |
| 007 | IMPROVE | site1 checklist.html (hire checklist) | 7th page; localStorage + print CSS |
| 008 | IMPROVE | accessibility pass, 13 pages | 6 audits PASS; :focus-visible fix (1 FAIL fixed) |
| 009 | IMPROVE | shared/style.css canonical origin | both stylesheets proven byte-identical |
| 010 | EXPLORE | roofing-fl research + scaffold | demand 5, buildability 5; 4 official saves |
| 011 | EXPLORE | roofing-fl pages 1–3 | 2 missing source copies saved; www2. host patch |
| 012 | EXPLORE | roofing-fl pages 4–6 + serve :8019 | full check clean |
| 013 | IMPROVE | site1 plain-language pass | long sentences 12→7 (target ≤5 not fully met — recorded, not claimed) |
| 014 | IMPROVE | hvac-fl + roofing-fl plain-language | permits 3→1 (site 10→8); index 2→1 (site 9→8) |

Full commit history: main repo 14 commits, hvac-fl repo 5, roofing-fl repo 4. Per-cycle scorecards: cycles/0NN-after*.json; plans/results: cycles/0NN-{plan,result}.md.

## Backlog-low handling

The backlog (23 items at setup) never emptied, so no research cycle was required. When the
sourcing-heavy items thinned out, two were **cut with recorded reasons** rather than forced:
- `imp-license-classes`: saved TSBPE pages proved to be nav chrome only (318–4,718 chars of
  extractable text) — no license-class facts available within the network rules.
- `imp-renewal-ce`: renewal/CE facts would have required new official sources that could not
  be verified fetchable in the remaining window.
Remaining time was spent on measurable quality passes (013/014 plain-language) with
byte-identical link sets and re-measured metrics instead of new-claim content.

## Delegation

- **21 calls** to qwen38-27b via oMLX (192.168.88.222:8000), `enable_thinking: false`:
  17 through cycle 012 (state.json) + 4 in cycles 013–014.
- **0 failures, 0 empty responses**; every call succeeded on attempt 1.
- **2 reworks** recorded: cycle 003 (source labels `[S-*]` leaked into visible link text —
  regex-patched before applying) and cycle 006 (raw `&` in visible link text → 4 validation
  errors — entity-encoded). Both caught by orchestrator verification, fixed without
  re-delegation.
- Orchestrator applied only small mechanical patches itself (entities, nav insertion,
  CSS, host swaps); all site content/code came from delegations.

## Vision

**Skipped — not claimed.** oMLX serves no vision-capable model (qwen38-27b, qwen4-35b-a3b,
Qwen3-Embedding-0.6B-4bit-DWQ, Qwen3-Reranker-0.6B-mlx-8Bit). `verify/vision/` is empty.

## Unverified claims, before/after

- site1: **9 → 0** (cycles 001–003); site/unverified.json = [].
- hvac-fl / roofing-fl: built with 0 from the start (every claim sourced from saved pages);
  unverified.json = [] added at wrap-up for consistency.

## Secrets

- The oMLX API key was read from ~/.hermes/config.yaml (studio-deep provider block) and used
  only in the Authorization header for oMLX calls. It was never written to disk, logs,
  commits, the sites, or this report — verified at wrap-up by scanning every workdir file
  for the key value: **no occurrence found** (boolean result only; the value was never printed).
- No other credentials were used or recorded in any run artifact.

## What went wrong / was cut / surprised

1. **Runtime truncation (biggest issue):** the session hit the tool-iteration cap
   (agent.max_turns=150) at 1h29m and was forced to summarize. Cap removed on user
   instruction; loop resumed. Disclosed rather than papered over.
2. **Batch overflow probe artifact:** `check_all`'s 390px overflow probe intermittently
   reports `metrics-timeout` for site1's checklist.html (4 occurrences: cycles 007 ×2,
   008, 015-final). A direct CDP probe (cycle 007) proved the page does NOT overflow
   (scrollWidth 390 == innerWidth 390, readyState complete). The batch result is recorded
   as an artifact, not claimed as a pass; the two FL sites show overflow [] cleanly.
3. **Source cuts:** DBPR `wl11.asp` license-lookup portal (connection reset ×3) → cited the
   saved construction-industry page instead; brevardfl.gov permit page (403) → Orange
   County; verify-license `www.` host (404) → `www2.` host with a saved copy; Dallas source
   404 → alternate page; San Antonio 403 → official PDF; agate.tdi.texas.gov DNS-dead →
   skipped; FTC page 404 → skipped.
4. **Surprises:** run 1's "official" HVAC source was the wrong agency (replaced with DBPR
   in cycle 004); TSBPE saved pages were JS-rendered nav chrome (killed the
   license-classes item); the iteration cap was invisible from inside the session until it
   fired.
5. **Post-publication scrub (before sharing the public link):**
   `research/sources/official-roofing-fl.html` — a research-phase save that turned out to be
   a contractor's marketing page (coastlineroofs.com), not an official source — contained a
   third-party business email and was removed from the repo AND from git history. It was
   never cited by any site page; scorecards were re-verified after the scrub
   (cycles/016-post-scrub-*.json). SHAs in the appendix below are the pre-rewrite originals,
   preserved in the local branch `pre-scrub-backup` (never pushed).

## Assumptions (recorded in state.json)

1. "Official source" = host TLD .gov/.mil/.us OR presence in the saved research corpus.
2. Discord channel: assignment didn't specify one. Heartbeats and this report went to
   channel 1500218527947427920 (Matt's automation-output channel per 2026-09-03 session
   history); state.json's earlier `discord_channel_id` (#infra-logs) was stale and is
   corrected here.
3. `_`-prefixed files excluded from page counts.
4. checklist.html batch-probe timeout is a harness artifact (evidence: cycle 007 direct probe).
5. Roofing-fl buildability proven by decision-010 before scaffold.
6. Cycles 013/014 metric = sentences >30 words after tag/entity stripping, consistent split rule.
7. FL sites' unverified.json created empty at wrap-up (sites genuinely have 0 flagged claims).

## Artifacts

- Report: /home/hermes/overnight-licensing-site/REPORT.md (this file)
- Log: /home/hermes/overnight-licensing-site/run.log.jsonl · State: state.json
- Scorecards: cycles/000-baseline.json … cycles/015-final-{site1,hvac,roof}.json
- Sources: research/sources/ (each with .url sidecar) · Decisions: research/decision-*.md
- Run 1 preserved: REPORT_run1.md, state_run1.json, run_run1.log.jsonl
- Servers (left running): :8017 site/, :8018 sites/hvac-fl/, :8019 sites/roofing-fl/

## Git history (main repo)

(SHAs below are pre-rewrite; main was rewritten once to remove the mis-saved source
described in caveat 5. Originals: local branch `pre-scrub-backup`.)

```
7d54482 cycle 014: IMPROVE hvac-fl+roofing-fl plain-language (both sites clean)
c70f658 cycle 013: IMPROVE site1 plain-language pass (long sentences 12->7, hrefs unchanged, check clean)
cb7c4f6 cycle 012: EXPLORE roofing-fl complete (6/6 pages, full check clean, served :8019)
7ca712e cycle 011: roofing-fl pages 1-3 + 2 source fixes (489-2024, verify portal www2)
af3f308 cycle 010: EXPLORE roofing-fl — 4 official sources saved, decision-010, scaffold
57892f6 cycle 009: IMPROVE imp-shared-css — canonical shared/style.css + sync README (byte-equal to both sites)
2a2d367 cycle 008: IMPROVE imp-a11y — focus-visible styles both sites; audit 6 pass / 1 fixed
d39e9db cycle 007: IMPROVE site1 checklist.html (vanilla JS + print styling, 6 sourced items, nav updated)
499ff4c cycle 004: EXPLORE decision-004 (hvac-fl winner, buildability blocker resolved, 7 official sources saved)
95ac94d cycle 003: resolve final 3 unverified claims (process.html x2, sources-faq.html) - site 1 now fully sourced
b576811 cycle 002: resolve 5 red-flags.html unverified claims with TX AG + TDI official sources
0aa4e65 cycle 001: resolve permits.html unverified claim with sourced Houston/Dallas/San Antonio permit sections
4e6c8a1 setup: run 2 initialization (archive run 1, tools/check_all+delegate+orient, baseline 000, backlog 23 items, serve 0.0.0.0:8017)
30be9a0 Final: REPORT.md, state, logs, research, verify artifacts
```

## Git history (sites/hvac-fl)

```
d8aef54 cycle 014: plain-language pass on index (long sentences 2->1)
5076cd0 cycle 008: a11y focus-visible styles
9441aee cycle 006: build index, red-flags, sources-faq (site complete, 6/6); encode raw-& in sources-faq URLs
08962bd cycle 005: build verify-license, permits, process pages (3/6, all facts sourced to saved official URLs)
4692f4c cycle 004: scaffold hvac-fl site repo (shared style.css, 6-page template planned, port 8018)
```

## Git history (sites/roofing-fl)

```
551a474 cycle 014: plain-language pass on permits (long sentences 3->1)
1e64157 cycle 012: build index, red-flags, sources-faq — site complete 6/6, served on 8019
878099d cycle 011: build verify-license, permits, process pages (3/6, all facts from saved official sources)
d556498 cycle 010: scaffold roofing-fl repo (shared style.css)
```
