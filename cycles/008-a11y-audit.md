# Cycle 008 — accessibility audit (both sites)

Scope: site1 (7 pages) + hvac-fl (6 pages), mechanical audits + WCAG contrast math.

## Findings
1. Heading order: PASS — no skipped levels, first heading h1 on all 13 pages.
2. Images: PASS — zero <img> elements on either site (text-only), alt-text moot.
3. Landmarks/lang: PASS — lang="en", <nav>, <main> present on all pages.
4. Checkbox labels: PASS — all 6 checklist inputs have label[for].
5. Contrast (WCAG AA, computed from :root palette): PASS — worst pair is footer
   --muted #6b6b6b on #ffffff at 5.33:1 (need 4.5); all others >= 5.86:1.
6. Nav tap targets: PASS — .site-nav a padding 0.5rem/0.35rem -> ~32px height.
7. **FAIL (fixed):** no :focus styles anywhere in assets/style.css.
   Fix: added :focus-visible rule (3px solid --accent-hover, offset 2px) for a, button,
   input, [tabindex]; synced to both sites' style.css.

## Verifiable delta
- git diff: site/assets/style.css + sites/hvac-fl/assets/style.css (focus-visible block).
- check_all re-run on both sites: see cycles/008-after-site1.json / 008-after-hvac.json.
