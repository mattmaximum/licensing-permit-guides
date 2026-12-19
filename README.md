# Licensing & Permit Guide Sites

Three plain-HTML informational sites covering trade licensing and permits, built during a single
autonomous agent run (December 19, 2026). Every factual claim links visibly to an official
government source, and a saved local copy of every cited page is kept in this repository.

## 🌐 Live on GitHub Pages

**https://mattmaximum.github.io/licensing-permit-guides/**

| Guide | Audience | Live path | In this repo | Pages |
|---|---|---|---|---|
| [Texas Plumbing — Licensing & Permits](https://mattmaximum.github.io/licensing-permit-guides/site/) | Texas | `/site/` | `site/` | 7 |
| [Florida HVAC — Licensing Guide](https://mattmaximum.github.io/licensing-permit-guides/sites/hvac-fl/) | Florida | `/sites/hvac-fl/` | `sites/hvac-fl/` | 6 |
| [Florida Roofing — Licensing Guide](https://mattmaximum.github.io/licensing-permit-guides/sites/roofing-fl/) | Florida | `/sites/roofing-fl/` | `sites/roofing-fl/` | 6 |

Final verified scorecard (`tools/check_all`): **0 unverified claims · 0 HTML validation errors ·
0 broken links** (81 + 60 + 67 links checked) · every cited source has a saved copy.

## Content rules (enforced by the run harness)

- Every licensing/permit claim links to an official source (`.gov`/`.mil`/`.us` or the saved corpus).
- Every cited source is saved under `research/sources/` with a `.url` sidecar.
- No business names, no price/fee claims, no legal advice.
- "Informational only" disclaimer in the footer of every page.
- Unverifiable claims would be flagged `data-unverified="true"` and collected in `unverified.json`
  (all three sites finished with empty files).

## The agent run

- **14 cycles**: 8 IMPROVE (official-source sweeps, unverified-claim resolution, accessibility
  pass, plain-language pass) + 6 EXPLORE (research → build → serve for the two Florida sites).
- **21 delegations** to a local LLM (qwen38-27b via oMLX, thinking disabled): 0 failures, 2 reworks.
- Full narrative: [REPORT.md](https://github.com/mattmaximum/licensing-permit-guides/blob/main/REPORT.md)
  · per-cycle plans/scorecards: `cycles/` · machine state: `state.json` · event log: `run.log.jsonl`.
- Harness: `tools/check_all` (page/source/validation/link/390px-overflow checks),
  `tools/delegate.py` (bounded delegation runner), `tools/orient.py` (cycle orientation).

## Repository layout

```
site/                  Texas plumbing guide (7 pages)
sites/hvac-fl/         Florida HVAC guide (6 pages)
sites/roofing-fl/      Florida roofing guide (6 pages)
shared/                Canonical stylesheet origin (single source of style.css)
research/sources/      Saved copies of every cited official source (+ .url sidecars)
research/decision-*.md Research decision records (site selection, source choices)
cycles/                Per-cycle plans, results, and scorecards (000-baseline … 015-final)
tools/                 check_all, delegate.py, orient.py (html-validate deps in tmp/tools/package.json)
verify/                Verification screenshots and JSON artifacts
archive/               Git bundles of the three original nested repos' histories
tmp/                   Delegation prompts/logs and probe scratch (profiles excluded)
REPORT.md              Final run report (honest accounting, caveats, git history)
```

> **Structure note:** during the run this work lived in four separate git repositories (the run
> repo plus one per site). They were flattened into this single repository for GitHub; the
> original per-site histories are preserved as git bundles in `archive/*.bundle`
> (restore any with `git clone archive/site-history.bundle`, for example).

## Running locally

```bash
python3 -m http.server 8017 --bind 0.0.0.0 --directory site
python3 -m http.server 8018 --bind 0.0.0.0 --directory sites/hvac-fl
python3 -m http.server 8019 --bind 0.0.0.0 --directory sites/roofing-fl
```

## Running the verification harness

```bash
cd tmp/tools && npm install          # installs html-validate used by check_all
cd .. && python3 tools/check_all site --sources research/sources --out cycles/check.json
```

## Disclosed caveats (details in REPORT.md)

- The run was truncated at 1h29m by the runtime's tool-iteration cap (`agent.max_turns: 150`),
  then resumed after the cap was removed; the 2h heartbeat was posted late.
- The batch 390px overflow probe intermittently reports `metrics-timeout` for `site/checklist.html`;
  a direct CDP probe proved the page does not overflow (harness artifact, recorded not claimed).
- Vision-based verification was **skipped**: no vision-capable model on the local endpoint.
- Scope cuts: the DBPR license-lookup portal was unreachable (connection reset ×3), a Brevard
  County permit page returned 403 (Orange County used), and saved TSBPE pages proved to be
  navigation chrome only (license-classes item cut).

## Disclaimer

Informational only — not legal advice. Licensing requirements change; always confirm with the
issuing agency. Sources were saved in December 2026.