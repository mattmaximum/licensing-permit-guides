# Cycle 013 — IMPROVE site1 (imp-plain-language)

Type: IMPROVE (site 1, plumbing-tx). Bounded: 2 pages, 2 delegations.

## Measurable criterion (set BEFORE delegating)
Baseline measured 2026-12-19 (~2h17m elapsed): site 1 has **12 sentences >30 words**
(metric: strip tags/entities, split on [.!?;:]+, count words).
- red-flags.html: 4 long sentences; process.html: 3; others: 5 total.
- **Target: total 12 -> <= 5** (rewrite the 7 long sentences in red-flags + process
  into <=30-word sentences; metric re-measured after).

## Constraints on the edit (wording-only)
- href set must be byte-identical before/after (verified by diff of extracted hrefs).
- No new/removed facts, claims, numbers. No business names, no $ amounts, no <script>.
- Structure, headings, footer disclaimer, <title> unchanged.

## Steps
1. Delegate red-flags.html rewrite (qwen38-27b, thinking off) -> tmp/cycle013_red-flags.out.html
2. Delegate process.html rewrite -> tmp/cycle013_process.out.html
3. Verify: href-set diff empty, no new external URLs, no $/script/flags, structure intact.
4. Apply, re-measure long-sentence metric, run check_all site, commit, write 013-result.md.

## Abort rule
If a delegation fails verification twice, revert that page (git) and record the cut.
