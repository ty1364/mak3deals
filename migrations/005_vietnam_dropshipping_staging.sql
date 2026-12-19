-- Additive staging schema for the Vietnamese dropshipping prototype.
-- This migration creates no catalog rows, accepts no payments, and places no orders.
CREATE TABLE IF NOT EXISTS vietnam_products (
    sku TEXT PRIMARY KEY,
    name_en TEXT NOT NULL,
    name_vi TEXT NOT NULL,
    description TEXT NOT NULL,
    brand TEXT NOT NULL,
    supplier_cost_vnd BIGINT NOT NULL,
    retail_usd_cents INTEGER NOT NULL,
    shipping_estimate_cents INTEGER NOT NULL,
    import_estimate_cents INTEGER NOT NULL,
    processing_bps INTEGER NOT NULL DEFAULT 300,
    processing_fixed_cents INTEGER NOT NULL DEFAULT 30,
    supplier_url TEXT NOT NULL DEFAULT '',
    stock_status TEXT NOT NULL DEFAULT 'unknown',
    compliance_status TEXT NOT NULL DEFAULT 'pending',
    compliance_evidence_url TEXT NOT NULL DEFAULT '',
    compliance_notes TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vietnam_settings (
    setting_key TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vietnam_supplier_checks (
    check_id TEXT PRIMARY KEY,
    sku TEXT NOT NULL,
    prior_cost_vnd BIGINT NOT NULL,
    current_cost_vnd BIGINT NOT NULL,
    stock_status TEXT NOT NULL,
    source_url TEXT NOT NULL DEFAULT '',
    operator_note TEXT NOT NULL DEFAULT '',
    checked_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vietnam_orders (
    order_token TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    destination TEXT NOT NULL,
    order_status TEXT NOT NULL,
    payment_status TEXT NOT NULL,
    refund_status TEXT NOT NULL DEFAULT 'none',
    fx_vnd_per_usd TEXT NOT NULL,
    subtotal_usd_cents INTEGER NOT NULL,
    estimated_total_cost_cents INTEGER NOT NULL,
    projected_profit_cents INTEGER NOT NULL,
    shipping_days_min INTEGER NOT NULL,
    shipping_days_max INTEGER NOT NULL,
    tracking_number TEXT NOT NULL DEFAULT '',
    actual_profit_cents INTEGER,
    reconciled_at TEXT
);
CREATE TABLE IF NOT EXISTS vietnam_order_items (
    order_token TEXT NOT NULL,
    sku TEXT NOT NULL,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    supplier_cost_vnd BIGINT NOT NULL,
    retail_usd_cents INTEGER NOT NULL,
    supplier_cost_usd_cents INTEGER NOT NULL,
    shipping_cents INTEGER NOT NULL,
    import_cents INTEGER NOT NULL,
    processing_cents INTEGER NOT NULL,
    tax_estimate_cents INTEGER NOT NULL DEFAULT 0,
    projected_profit_cents INTEGER NOT NULL,
    PRIMARY KEY (order_token, sku)
);
CREATE TABLE IF NOT EXISTS vietnam_order_events (
    event_id TEXT PRIMARY KEY,
    order_token TEXT NOT NULL,
    event_type TEXT NOT NULL,
    customer_message TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vietnam_purchase_requests (
    request_id TEXT PRIMARY KEY,
    order_token TEXT NOT NULL,
    sku TEXT NOT NULL,
    supplier_url TEXT NOT NULL,
    quoted_cost_vnd BIGINT NOT NULL,
    request_status TEXT NOT NULL DEFAULT 'manual_review',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vietnam_refund_requests (
    request_id TEXT PRIMARY KEY,
    order_token TEXT NOT NULL,
    reason TEXT NOT NULL,
    request_status TEXT NOT NULL DEFAULT 'pending_review',
    created_at TEXT NOT NULL,
    reviewed_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS vietnam_order_assignments (
    order_token TEXT PRIMARY KEY REFERENCES vietnam_orders(order_token) ON DELETE CASCADE,
    partner_id TEXT NOT NULL,
    assigned_by TEXT NOT NULL,
    assigned_at TEXT NOT NULL
);
ALTER TABLE vietnam_orders
    ADD COLUMN IF NOT EXISTS stripe_checkout_session_id TEXT NOT NULL DEFAULT '';
ALTER TABLE vietnam_orders
    ADD COLUMN IF NOT EXISTS stripe_checkout_url TEXT NOT NULL DEFAULT '';
ALTER TABLE vietnam_orders
    ADD COLUMN IF NOT EXISTS stripe_payment_intent_id TEXT NOT NULL DEFAULT '';
ALTER TABLE vietnam_orders
    ADD COLUMN IF NOT EXISTS checkout_key TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS idx_vietnam_orders_checkout_key ON vietnam_orders(checkout_key);
CREATE TABLE IF NOT EXISTS vietnam_payment_events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    order_token TEXT NOT NULL DEFAULT '',
    processed_at TEXT NOT NULL
);
ALTER TABLE vietnam_products
    ADD COLUMN IF NOT EXISTS image_url TEXT NOT NULL DEFAULT '';
ALTER TABLE vietnam_products
    ADD COLUMN IF NOT EXISTS image_source_url TEXT NOT NULL DEFAULT '';
ALTER TABLE vietnam_products
    ADD COLUMN IF NOT EXISTS image_rights_status TEXT NOT NULL DEFAULT 'pending';
ALTER TABLE vietnam_products
    ADD COLUMN IF NOT EXISTS image_rights_evidence_url TEXT NOT NULL DEFAULT '';
CREATE INDEX IF NOT EXISTS idx_vietnam_orders_created ON vietnam_orders (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_vietnam_events_order ON vietnam_order_events (order_token, created_at);
CREATE INDEX IF NOT EXISTS idx_vietnam_purchase_order ON vietnam_purchase_requests (order_token, request_status);
