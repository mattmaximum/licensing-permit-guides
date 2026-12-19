# Decision 010 — EXPLORE #2 candidate: roofing-fl

Date: 2026-12-19 (cycle 010)

## Candidate
Roofing contractors, Florida (trade + state licensing + county permits).

## Scores
- Search demand: 5/5 — same tier as hvac-fl (Florida storm cycle keeps roofing high-intent;
  home-improvement searches cluster around roof replacement/repair).
- Buildable in one cycle series: 5/5 — PROVEN playbook: cycle 004 established that Florida
  contractor licensing is documented on readable DBPR pages. New official sources fetched
  this cycle (all HTTP 200, saved):
  1. official-fl-certified-roofing-contractor (DBPR CILB 5-I checklist: state certification
     exam, 4 years experience/education combo, license within 4 years of exam score,
     financial proof, endorsement path for out-of-state licensees)
  2. official-fl-cilb5i-roofing-application (CILB 5-I application PDF)
  3. official-hillsborough-work-exempt-from-permits (county: roof repair/replacement
     non-structural MAY be exempt with restrictions; cosmetic work exempt; otherwise permit
     required — conditional wording, must be phrased carefully)
  4. official-fl-building-code-roofing-fact-sheet (Florida Building Code roofing fact sheet)
  Reusable hvac-fl sources (general contractor, apply to roofing): construction-industry
  portal, ch. 489 statute, FL AG protect-yourself, FDACS contractor scams.

## Alternatives rejected
- pest-tx (D=4, B=4): no state permit pathway -> permits page would be thin; structural tie
  already lost in run 1.
- plumbing-nc (D=3.5): lower demand; NCAJ/NC licensing pages unproven.
- hvac-tx (D=4): TDLR does not license plumbers analog — TX HVAC licensing is local/less
  standardized; weaker official-source story.
- landscaping-nc: demand too low.

## Decision
BUILD roofing-fl as sites/roofing-fl (own git repo), serve on port 8019.
Page set identical to hvac-fl: index, verify-license, permits, process, red-flags, sources-faq.
Build: cycle 011 (pages 1-3) + cycle 012 (pages 4-6 + serve + full check).
