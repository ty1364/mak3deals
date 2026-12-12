# Mak3Deals — MagicPath storefront handoff (Directive 006)

Status: APPROVED TO PROCEED — isolated design review and staging qualification only. No individual concept has been selected by the founder for implementation.

Baseline: `6f0a22d469c20b467aaaf294e5f13934412a4186` on `review/vietnam-storefront-redesign`. This branch contains design reference files only, not a change to the Flask storefront or production assets.

## Three interactive concept source snapshots

- `01-premium-international/GeneratedComponent.tsx`: ivory and forest green; editorial retail.
- `02-modern-marketplace/GeneratedComponent.tsx`: charcoal, white and orange; shopping-first.
- `03-vietnamese-heritage/GeneratedComponent.tsx`: deep red and warm gold.

The TSX files are exact component source snapshots of the updated MagicPath revisions (React/TypeScript). They are not standalone apps or production components. To preview, use a separate local React/TypeScript sandbox with React installed, import the named GeneratedComponent export from the desired file, and render it in the root. Do not introduce a new frontend framework dependency into the existing Flask app solely for this review. Translate the selected design into existing Jinja/CSS/JS after founder approval.

## Initial catalog

| SKU/product | Observed VND cost | Proposed USD retail |
|---|---:|---:|
| VN-TRUNG-NGUYEN-PREMIUM-425 — Premium Blend 425g | 216969 | 19.99 |
| VN-TRUNG-NGUYEN-LEGEND-204 — Legend Classic 3-in-1, 12 x 17g | 53000 | 9.99 |
| VN-BAO-TIN-S3-500 — Chồn Nâu S3 Black 500g | 112500* | 16.99 |
| VN-BAO-TIN-S4-500 — Chồn Nâu S4 Gold 500g | 112500* | 16.99 |
| VN-BAO-TIN-S3-S4-1KG — S3/S4 combo 1kg | 225000 | 29.99 |

*Individual costs are estimates from the bundle, not standalone supplier quotes. All supplier costs are observed retail listings, not negotiated wholesale or landed costs.

## Rowan assignment

1. Fetch this branch into an isolated worktree, preserving unrelated edits and production.
2. Review all three source snapshots and render desktop previews. Return screenshots for founder selection. Do not assume any one theme is approved.
3. Obtain original, authorized supplier images from the founder or supplier. Match exact SKU/packaging, locally host approved assets, and document provenance. External reference URLs in the source are temporary, not verified supplier endorsements, usage licenses, or evidence of compliance. The Legend Classic image rendered incompletely in the latest inspected preview; fix this before visual acceptance. No generated branded packaging or fabricated reviews.
4. After explicit design selection, port the chosen layout into the existing staging Flask templates and CSS/JS; preserve server-side catalog, CSRF, feature flag, availability/compliance/profit gates and simulated checkout. Demo saved products and detail overlays are reference interactions, not production commerce implementations. Keep categories expandable beyond coffee; no separate mobile site.
5. Run full regression suite (`python -m unittest discover -s tests -v`), compilation, git diff --check, desktop browser checks for product images, search, sorting, price, navigation, card alignment, and blocked purchases; basic responsive compatibility only. Provide exact commit, results, screenshots, defects and staging URL.
6. Return for visual and technical approval; no merge/deploy or live payments, customer orders, supplier purchases, or customer messages.

All three MagicPath builds completed. No Flask regression results were obtained for these design-only files. Commercial readiness (including licensing, import compliance, shipping rates, image rights and supplier validation) is outstanding. Original private messages and screenshots are intentionally excluded from this public repository.

## Founder-approved pricing copy correction

Customer-facing pages and product detail overlays must not display 'Proposed US prices', 'Proposed price', or equivalent internal pricing terminology. Display the numeric USD retail prices normally; keep proposed pricing and cost assumptions in internal documentation/admin only. Preserve staging notices and disabled purchase controls until authorized. Apply the same wording rule when porting to Flask, including removal of the old 'proposed retail' label and 'Proposed USD prices' text.

## Founder copy update and expedited launch scope

Remove redundant SHOP VIETNAM kicker entirely; use simple All products catalog heading. Prioritize a minimal manually fulfilled dropship launch over additional features. Keep purchase controls disabled until owner explicitly authorizes release, supplier/forwarder confirms commercial fulfillment, actual landed cost and delivery terms are known, required business/tax and product import compliance are verified, and checkout/refund/tracking tests pass. Remove public supplier sourcing links and internal review text from final customer-facing storefront (retain provenance internally). MagicPath sync is blocked by its external agent API quota; these GitHub snapshots carry the requested correction.
