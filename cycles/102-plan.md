# Cycle 102 plan — claim-support audit (run 3, §3)

## Goal
Prove that citations SUPPORT claims, not merely exist. 122 claims across 19 pages
(site 49, hvac-fl 33, roofing-fl 40) extracted by tools/claim_audit.py.

## Steps
1. ✅ Extract claims (done, prior segment): 122 claims / 19 pages.
2. ✅ One audit job per page with claims (19 briefs dropped; site/roofing-fl/hvac-fl).
3. Harness fix mid-cycle: audits at max_tokens 8000 exhausted the budget on reasoning
   (finish=length, reasoning_tokens=8000, empty content) on every multi-claim page.
   Bumped audits to 16000; re-queued 9 affected jobs. Single-claim pages (index) passed
   at 8000. Recorded in ledger; mode per job in jobs/ledger.jsonl.
4. Daemon hygiene: old daemon process survived wrapper kill → two daemons briefly ran
   concurrently; killed stale process, re-queued its 4 orphaned jobs, removed duplicate
   queue file. Single daemon now (pid 3027062, POOL_N=4).
5. Confirm each verdict deterministically (claim_audit.py confirm): quote must be an exact
   whitespace-normalized substring of the saved source, else UNSUPPORTED.
6. For every non-SUPPORTED claim: sidekick rewrite job (self-contained brief with the
   claim, the source text, and the verdict reason). Max 2 re-queues, then orchestrator
   fix logged as rework.
7. Re-audit fixed pages; target 100% claims_supported per site.
8. Cut padding: TX license-types blurb repeated across pages (check site/licenses.html).
9. check_all on all 3 sites → cycles/102-after.json; commit; push gate per §5.

## Parallel (orchestrator, while audits drain)
- 20 new official sources saved for cycles 104+ (electrical-pa ×7, contractor-tx ×6,
  plumbing-nc ×7) + research/decision-104.md.
- 20 fact-extraction jobs queued (draft mode, thinking off, 6000 tokens).

## Current state (20:40 UTC)
- Audits done: 6 ok (site-index, roofing-fl index/process/verify-license, hvac-fl-index),
  3 in flight (roofing-fl permits/red-flags/sources-faq), 11 queued.
- Verdicts so far: 11 SUPPORTED / 9 PARTIAL / 5 UNSUPPORTED / 2 MISSING-CONDITION /
  95 NO-VERDICT.
- Heartbeat 2 due 21:10:33 UTC.