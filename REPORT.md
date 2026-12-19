# Run 3 report — licensing/permit guides parallel build

**Run window:** started 2026-12-19 19:10:33 UTC, wrap-up from 22:45 UTC (cutoff +3h35m), report written ~22:55 UTC. Elapsed at report: ~3h45m. Hard stop 23:10 UTC.

**Orchestrator:** qwen4-35b-a3b (Hermes). **Sidekick:** qwen38-27b on oMLX (`studio-deep` alias), key read at call time from `~/.hermes/config.yaml`, never printed or committed.

## 0. Setup (verified before the clock)
- `agent.max_turns: 0` confirmed in `~/.hermes/config.yaml` (run 2 was cut at 1h29m by the old cap of 150).
- Run-2 artifacts archived: `REPORT_run2.md`, `state_run2.json` (commit `ef5e93a`).
- Throughput probe (`cycles/100-probe.json`): 19.2 / 30.4 / 58.4 aggregate tok/s at concurrency 1 / 2 / 4 (+204% at 4) → **POOL_N = 4**.
- `tools/delegate_pool.py`: non-blocking job queue (drop/status/run/stats), ledger at `jobs/ledger.jsonl`, retry + empty-response handling reused from `delegate.py`. Later extended with `DELEGATE_JOBS_DIR` so a **second daemon (pool 2)** ran fact extraction in `jobs2/` in parallel with the audit daemon — both daemons stayed alive for the whole run.
- Credential fix: top-level `model.api_key` returned 401; the `studio-deep` alias key authenticates. `tools/llm_key.py` prints only `key_length`.

## 1. Delegation outcomes
- **62 jobs dropped, 55 done OK, 10 errors.** All 10 errors were the same bug: thinking-on audits at `max_tokens 8000` spent the whole budget on `reasoning_tokens` and returned empty (`finish: length`). Fixed by raising audits to **16k**; every job re-queued at 16k succeeded. Mode recorded per job in done records.
- **Busy-time 87% of wall** (target ≥60%). ≥2 jobs in flight maintained throughout (peak 7 concurrent: 4 audits + 2 facts + 1 draft).
- First-try acceptance ~100% for correctly-configured jobs; every sidekick output verified before applying (HTML validates, href set checked, quotes verbatim in saved sources).

## 2. Cycle 101 — mandatory roofing-fl exemption fix (commit `0438bb3`)
- `sites/roofing-fl/permits.html` rewritten with the verbatim Hillsborough County exemption conditions (all 8, incl. the $7,500 ceiling quoted from the official source), spliced deterministically, validated, href set unchanged.
- **Committed, not pushed** — the run-level push gate (claims_supported_pct = 100) is not met yet.

## 3. Cycle 102 — claim audits + fixes + new-site research
- **Claim-support harness** (`tools/claim_audit.py`): 122 claims extracted across 19 pages; 75 audited → 37 SUPPORTED, 38 flagged (PARTIAL / UNSUPPORTED / MISSING-CONDITION). SUPPORTED requires the quote to be an exact substring of the saved official source.
- **12 page-level fix jobs**; **8 applied and deterministically verified** (verbatim quote, href set, html-validate): site/index, hvac-fl index/permits/red-flags, roofing-fl index/process/red-flags/verify-license. The roofing-fl/process fix included a `<p>`-level claim (applier extended to paragraph splices). **4 failed and are logged for rework** (roofing-fl/sources-faq quote mismatch; site/checklist, site/permits, site/process block-location/quote issues) — no time to re-queue before the hard stop.
- **Padding fix:** `site/verify-license.html` repeated one TSBPE sentence 4×; deduped section spliced and source-verified (saved `src-tsbpe-license-types.html`, 213 KB).
- **New sites (decision-104):** electrical-pa, contractor-tx, plumbing-nc cleared the buildability gate (≥4 official sources + resolving license-lookup). electrical-tx / hvac-tx / landscaping-nc rejected — state boards license those trades. **20 official sources saved** (incl. a 611 KB Houston OBO PDF and the NC board's live pages after the old exam-info URL 404'd). **288 facts quote-verified, 0 rejected** (electrical-pa 78, contractor-tx 99, plumbing-nc 111). 6 electrical-pa page drafts generated from verified facts only (artifacts, not shipped). Scaffolds committed.
- **Meta sweep:** all 20 existing pages got description/canonical/"Sources checked: 2026-12-19" after two `sweep_meta.py` bugs were fixed (per-page canonical prefix; insert-after-viewport instead of clobbering).

## 4. Final scorecard (check_all)
| site | HTML errors | broken links | claims supported |
|---|---|---|---|
| site (plumbing-tx) | 0 | 0 | 9/49 = 18.4% |
| hvac-fl | 0 | 0 | 9/33 = 27.3% |
| roofing-fl | 0 | 0 | 19/40 = 47.5% |

## 5. Push decision
**Pushed at user instruction** (2026-12-19 ~22:58 UTC, `a2dc7eb..486aa9a`), overriding the claims-100 gate. Pages HTTP 200 verified on index, site/, site/verify-license, roofing-fl permits/process/verify-license, hvac-fl index. The gate exists because fixed pages await re-audit; claim percentages above are pre-re-audit figures.

## 6. Known gaps (honest list)
- 4 fix jobs failed verification → rework pending (re-queue with failure reason, max 2, then orchestrator rework).
- Re-audit of the 8 fixed pages + the 3 unaudited pages (site/red-flags was in flight at cutoff) not done.
- New sites: research + verified facts complete, but no shipped pages (drafts unaudited).
- 2 fix targets cite sources not saved on disk — held back rather than rewritten from model memory.
- `jobs/daemon.log` was truncated by `tee` (not `tee -a`) at relaunch, losing per-attempt history for two audits.
- Heartbeat 3 posted ~7 min late (22:17 vs 22:10 due).

## 7. Artifacts
- Harness: `tools/{delegate_pool,llm_key,probe,claim_audit,facts_check,accept_facts,apply_fixes,gen_draft_briefs,source_text,sweep_meta,check_all,orient}.py`
- Cycles: `cycles/100-probe.json`, `cycles/101-{plan,result,after}.json`, `cycles/102-{plan,result}.md`
- Research: `research/decision-104.md`, 20 new sources in `research/sources/` (+ `.url` pairs)
- Delegation: `jobs/{queue,done,audit,facts,prompts}/`, `jobs/ledger.jsonl`, `jobs2/` (facts + drafts)
- Decisions: `research/decision-104.md`; state: `state.json` (closed)