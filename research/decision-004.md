# Research Decision — Cycle 004 (Run 2, EXPLORE)

Date: 2026-12-19 (UTC). Evidence: research/candidates.json (run 1), research/decision.md (run 1
scoring), saved SearXNG sets research/sources/search-hvac-fl-demand*.json, and NEW official
sources fetched this cycle (all saved under research/sources/).

## Buildability update for hvac-fl (run 1 blocker resolved)
Run 1 scored hvac-fl B=3 because Chapter 489 is dense (406k chars) and the DBPR search
portal looked hard to source. This cycle fetched readable, saveable official sources:

| Source (saved) | URL | Status | Use |
|---|---|---|---|
| official-fl-construction-industry | https://www2.myfloridalicense.com/construction-industry/ | 200 (87k chars) | certified (C-codes) vs registered (R-codes) contractors; "users can verify licenses by name or license number" |
| official-fl-registered-ac-contractor | https://www.myfloridalicense.com/CheckListDetail.asp?xactCode=1033&clientCode=0614&XACT_DEFN_ID=3317 | 200 | Registered Air Conditioning Contractor application requirements |
| official-fl-certified-ac-contractor | https://www.myfloridalicense.com/intentions2.asp?chBoard=true&boardid=06&professionid=0601 | 200 | Certified Air Conditioning Contractor licensing portal page |
| official-hvac-fl-fix1 (run 1) | https://www.flsenate.gov/Laws/Statutes/2021/Chapter489/All | 200 | Ch. 489: Construction Industry Licensing Board, registration, certification |
| official-orangecounty-mechanical-permit | https://www.orangecountyfl.net/PermitsLicenses/Permits/MechanicalPermit.aspx | 200 | Mechanical permit issuance facts (owner-builder disclosure, notice of commencement, change-out/ductwork, info required) |
| official-flag-protect-yourself-contractors | https://www.myfloridalegal.com/consumer-protection/how-to-protect-yourself-contractors | 200 | Red flags: 3 written itemized estimates, high-pressure tactics warning, DBPR complaint check (850) 487-1395 |
| official-fdacs-contractor-scams | https://www.fdacs.gov/Consumer-Resources/Scams-and-Fraud/Service-Contractor-Scams | 200 | Red flags: never cash-only, written estimate, justify bids, check license/complaint history via DBPR |

Cut recorded: myfloridalicense.com/wl11.asp (the DBPR search portal itself) resets
connections from this host after 3 attempts — verification page will cite the saved
construction-industry page ("verify licenses by name or license number") instead of
linking the un-fetchable portal. Brevard County HVAC permit page: 403 (bot wall), skipped.
Run 1's saved "official-hvac-fl" was the wrong agency (Office of Financial Regulation);
excluded from citations.

## Re-scored table (D = demand from saved evidence, B = buildable now)
| Candidate | D | B | Total | Notes |
|---|---|---|---|---|
| **hvac-fl** | **5** | **4** | **9** | Demand #1 among unbuilt (search-hvac-fl-demand1/2); 7 readable official sources now saved; only loss = JS/conn-reset search portal (worked around). |
| roofing-fl | 5 | 3 | 8 | Same Ch. 489 density; verify page JS-gated; run 1 fix passes never landed a strong roofing source. |
| pest-tx | 4 | 4 | 8 | Readable TDA sources but NO permit pathway — structurally incoherent for this template (run 1 tie-break logic). |
| plumbing-nc | 4 | 3 | 7 | Official page thin (2.4k chars). |
| hvac-tx | 4 | 3 | 7 | TDLR portal JS/cookie-gated (534 chars). |
| landscaping-nc | 3 | 2 | 5 | Weakest demand; thin official page; no permit pathway. |
| pest-ca | 4 | 5 | 9 | Run 1 tie-break loss: no permit pathway. |
| plumbing-tx | 4 | 5 | 9 | Already built (site 1). |

## Winner
**hvac-fl** — "How to verify an HVAC/AC contractor and pull a mechanical (HVAC) permit in
Florida." Highest total among buildable candidates (9) and the only top-demand candidate
whose official sources are now readable and saveable. Template: same 6-page set and
content rules as site 1, built in sites/hvac-fl/ as its own git repo, served on port 8018.

## Assumptions
- Orange County used as the worked permit example (only county source that fetched; Brevard 403).
- "Mechanical permit" is the Florida/county term covering HVAC work; site will use both words.
- Statute page cited for the licensing framework only; page-level claims cite the readable DBPR pages.
