# Vietnamese collection dropshipping prototype (staging only)

This prototype is intentionally isolated on branch `codex/vietnam-dropshipping-stage`. It adds no live sales or payment behavior to the deployed Mak3Deals service.

## Safety boundary

- Every `/vietnam` route returns 404 unless `MAK3DEALS_DROPSHIPPING_STAGING=1` is set.
- The partner dashboard additionally requires a separate `MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN`.
- Checkout accepts only `.test` customer email addresses and records `simulation_only_no_charge`.
- Supplier requests are stored as `manual_review`; the application does not submit them to a supplier.
- Shipment updates and customer notification messages are timeline records only. Nothing is emailed.
- Cancellation/refund decisions are simulated records. No payment processor is connected and no refund is issued.
- Catalog images are clearly marked as pending supplier-approved photography; the CSS product art is illustrative, not a real package image.
- Sample supplier links and compliance evidence are blank. No product is orderable until the staging partner supplies an HTTPS source, confirms availability, and records product-specific evidence and notes.
- No external sourcing or purchasing credentials are included.

## Local staging run

In PowerShell from the repository root:

```powershell
$env:MAK3DEALS_DROPSHIPPING_STAGING = '1'
$env:MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN = 'replace-with-a-local-staging-secret'
$env:MAK3DEALS_DATABASE = 'vietnam-staging.sqlite3'
$env:MAK3DEALS_SECRET_KEY = 'replace-with-a-random-local-session-secret'
python app.py
```

Open `/vietnam`. The operator opens `/vietnam/partner/login` and uses the staging token. Do not reuse this local token or `.test` checkout flow for a public service.

## Price model

The initial retail prices and supplier costs are the values supplied in the product brief. The exchange rate defaults to **25,000 VND/USD only as an explicit demo assumption**. Shipping, import, and tax estimates are manually configurable. Processing defaults to 3% plus $0.30. The displayed projected margin subtracts converted supplier cost, shipping, import, processing, the configured tax placeholder, and the configured minimum margin gate from proposed retail. Values are not live supplier quotes, landed-cost calculations, tax advice, or a promise of profit. The Bảo Tín single-bag VND costs are marked as estimates derived from the supplied bundle cost.

Price and stock reviews are timestamped in `vietnam_supplier_checks`. Orders snapshot their FX and modeled costs. Operators can enter actual costs to reconcile simulated profit after the fact.

## Acceptance checks

Run:

```powershell
python -m unittest tests.test_vietnam_dropshipping -v
```

The tests cover default-off route gating, the five-item seed catalog, VND conversion and cost arithmetic, product-specific sale gates, simulated checkout, unsent manual supplier requests, tracking, cancellation/refund review, and actual-profit reconciliation.

## Owner-only decisions before any real commerce

The prototype does not settle product authenticity, food/export/import compliance, customs costs, tax nexus, consumer protection, returns policy, supplier contracts, freight arrangements, payment processor, customer email provider, production credentials, or final pricing. These require owner/operator and qualified professional review before any launch. No deployment or live commerce activation is part of this branch.
