# Shared assets (cycle 009)

Canonical source of truth for assets shared by 2+ sites.

- `style.css` — site stylesheet. Currently byte-identical to:
  - `site/assets/style.css` (plumbing-tx, served :8017)
  - `sites/hvac-fl/assets/style.css` (hvac-fl, served :8018)

## Sync procedure
Sites are independent git repos served independently (each `python3 -m http.server`
serves its own directory), so each site keeps its own served copy. To propagate a change:
1. Edit `shared/style.css` here.
2. Copy to each site: `cp shared/style.css site/assets/style.css` and
   `cp shared/style.css sites/hvac-fl/assets/style.css`.
3. Commit in each repo separately; re-run `tools/check_all` on each site.
4. Verify byte-equality: `diff shared/style.css site/assets/style.css` (exit 0).

When a 3rd site is added, copy style.css into its `assets/` the same way.
