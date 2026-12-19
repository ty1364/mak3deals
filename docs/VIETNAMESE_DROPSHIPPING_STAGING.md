# Mak3Deals Vietnam commerce staging

This feature is developed on `codex/directive-012-commerce-foundation`, based on the current `main` branch. It is opt-in staging code; no public launch, live checkout, supplier purchase, customer email, or production deployment is included.

## Safety boundary

- Every `/vietnam` route returns 404 unless `MAK3DEALS_DROPSHIPPING_STAGING=1` is set.
- Staging initializes its catalog tables in the application database only when the feature flag is enabled.
- Customer checkout accepts `.test` addresses. With no gateway credentials it records a no-charge simulation; with valid `sk_test_` and `whsec_` credentials it can open Stripe test-mode Checkout. Live Stripe keys are rejected. A browser success redirect never marks an order as paid; only a valid, recent Stripe signature can do that.
- Checkout submissions carry a database-unique idempotency key; Stripe session creation also sends an idempotency key. Duplicate submissions return to the existing order/session rather than creating another order.
- A `checkout.session.completed` event confirms payment only when Stripe reports `payment_status=paid`. Signature timestamp tolerance is five minutes and event IDs are stored once.
- The administration and fulfillment portals use separate server-side secrets: `MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN` and `MAK3DEALS_FULFILLMENT_PARTNER_TOKEN`. `MAK3DEALS_FULFILLMENT_PARTNER_ID` defaults to `hoa`. Portal sessions expire after eight hours and are invalidated when their configured token changes.
- The administration portal is `/vietnam/admin/login` and `/vietnam/admin`. The partner portal is `/vietnam/partner/login` and `/vietnam/partner`.
- Hoa can see only orders assigned to her partner ID. Her interface does not expose supplier costs, estimated profit, admin pricing, purchase approval or refund controls.
- A supplier request is an unsent manual-review record. The admin must record that a human purchase was completed before assigning the order to fulfillment. The app never contacts a supplier.
- Partner receipt and tracking changes are staged order events. No external customer notification is sent.
- Refund and cancellation decisions are simulated records; no payment processor is connected and no money moves.
- Product photography in the design is third-party reference imagery until an administrator records an HTTPS image URL, source URL, permission-evidence URL and marks image rights approved. The image-rights gate blocks ordering until those fields are complete. The staging app does not determine whether evidence is legally sufficient; no product is orderable by default.
- Product availability, supplier prices, FX, landed costs, taxes, courier rates, delivery timing, food-import obligations, customer policies and licenses are not validated for commercial sale.

## Local staging

From the repository root in PowerShell:

```powershell
$env:MAK3DEALS_DROPSHIPPING_STAGING = '1'
$env:MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN = 'set-a-unique-local-admin-secret'
$env:MAK3DEALS_FULFILLMENT_PARTNER_TOKEN = 'set-a-different-local-partner-secret'
$env:MAK3DEALS_FULFILLMENT_PARTNER_ID = 'hoa'
$env:MAK3DEALS_DATABASE = 'vietnam-staging.sqlite3'
$env:MAK3DEALS_SECRET_KEY = 'set-a-random-local-session-secret'
$env:DATABASE_URL = ''
python app.py
```

Open `/vietnam`. Do not reuse staging secrets on a deployed service.

## Remote phone review

The separate free Render review service may use a temporary SQLite file only when both `MAK3DEALS_DROPSHIPPING_STAGING=1` and `MAK3DEALS_ALLOW_EPHEMERAL_SQLITE_STAGING=1` are set. This exception is limited to opt-in staging and does not relax the production `DATABASE_URL` requirement. Set a fresh `MAK3DEALS_SECRET_KEY`, separate high-entropy admin and partner tokens, and `MAK3DEALS_COOKIE_SECURE=1`; do not put any production credentials or database URL on this service. Render's free filesystem is ephemeral, so carts, orders, and demo edits can disappear on restart or redeploy. Use this link for visual and workflow review only.

## Reference pricing model

Catalog supplier amounts and USD listing prices are supplied reference figures, not confirmed quotes or landed costs. VND/USD defaults to 25,000 only as a demo assumption. Shipping, import, tax and payment costs are manually configurable placeholders. The Bảo Tín per-bag amounts are estimates derived from the bundle price. The model separates projected profit from actual entered costs, but it is not an accounting, tax or legal determination.

## Checks

Run the isolated staging suite with no hosted database URL:

```powershell
$env:DATABASE_URL = ''
$env:RENDER = ''
python -m unittest tests.test_vietnam_dropshipping -v
```

The suite covers default-off route gating, catalog gates, currency arithmetic, role separation, assigned-order visibility, staged receipt and tracking, stock/margin rechecks, test-only Stripe checkout, signed webhook confirmation, duplicate event handling and live-key rejection. Stripe test mode has not been run against a real Stripe account. Production customer auth integration, email delivery, shipping rate tables, product CRUD, document/image uploads and real commerce remain unfinished.
