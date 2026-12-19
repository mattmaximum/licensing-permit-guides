# Stage 2 — Prioritization Decision

Date: 2026-12-19 (UTC). Evidence: `research/candidates.json`, saved SearXNG result sets in `research/sources/search-*.json`, saved official pages `research/sources/official-*.html`.

## Scoring
Criteria (1–5 each): **D** = search demand supported by saved evidence; **B** = buildable in one night (official sources fetchable + readable; rules simple enough to explain accurately). Total = D + B. Tie-break: smaller scope.

| Candidate | Trade / Place | D | B | Total | Notes (evidence) |
|---|---|---|---|---|---|
| plumbing-tx | Plumbing / Texas | 4 | 5 | **9** | TDLR/TSBPE license lookups rank top of demand queries (`search-plumbing-tx-demand*.json`); tsbpe.texas.gov license-types page fetched and readable (8.1k chars of text); license tiers (Master/Journeyman/Tradesman) are simple to explain; permits are genuinely local-city items so the "pull a permit" half of the site concept has a real answer. |
| pest-ca | Pest control / California | 4 | 5 | **9** | pestboard.ca.gov lookup ranks #1 (`search-pest-ca-demand1.json`); readable official page; rules simple. TIE-BREAK LOSS: pest control involves no building-permit pathway, so "and pull a permit" is structurally unanswerable — site concept incoherent. |
| hvac-fl | HVAC / Florida | 5 | 3 | 8 | Strong demand (ServiceTitan/CLR guides, MyFloridaLicense lookups) but Chapter 489 statutes are dense (certified vs registered vs unrestricted); saved official source is the 406k-char statute page — accurate explanation is hard in one night. |
| roofing-fl | Roofing / Florida | 5 | 3 | 8 | Strong demand incl. Orange County roof-permit page; but verify page is JS-gated ("Loading...") and roofing licensing sits in the same dense Chapter 489. |
| pest-tx | Pest control / Texas | 4 | 4 | 8 | TDA pages readable; same structural problem as pest-ca (no permit pathway). |
| plumbing-nc | Plumbing / North Carolina | 4 | 3 | 7 | Board FAQ exists but saved official page is thin (2.4k chars); NC plumbing rules moderately simple. |
| hvac-tx | HVAC / Texas | 4 | 3 | 7 | TDLR verify portal is JS/cookie-gated (534 chars fetched) — official source barely readable; ACR rules moderately simple. |
| landscaping-nc | Landscaping / NC | 3 | 2 | 5 | Weakest demand (board itself calls licensing "lesser known" per Coates' Canons); official .gov page thin (1.7k chars, no license content); no permit pathway. |

## Winner
**plumbing-tx** — "How to verify a plumbing contractor and pull a plumbing permit in Texas."

Reasoning (per tie-break + concept fit): pest-ca ties on total (9) but loses the tie-break because a pest-control site cannot answer "when is a permit needed / how to pull one" — there is no permit pathway, which guts half the site template. plumbing-tx keeps the full template coherent: TSBPE license verification is well-documented and its license tiers are simple; plumbing permits are a real, local-building-department process that a guide can explain generically and accurately. Its official sources (tsbpe.texas.gov, tdlr.texas.gov) were fetchable and readable without login or CAPTCHA. Demand evidence shows dedicated license-lookup intent at the top of results.

## Assumptions
- Demand scored from saved SearXNG result quality/relevance (no search-volume API reachable under network rules).
- "Buildable" readability judged from extracted text length and presence of license/permit content in the fetched official pages.
- Texas plumbing permits are issued locally (city/county), not by TSBPE — this claim will be sourced during build or flagged `data-unverified` if no official source is found.
