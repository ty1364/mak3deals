"""Feature-flagged Vietnamese dropshipping prototype.

Everything in this module is staging-only. It records simulated payment/order
events, never charges a customer, emails a customer, or places a supplier order.
"""

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
import hmac
import os
import re
import secrets
from urllib.parse import urlparse

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for


bp = Blueprint("vietnam", __name__, url_prefix="/vietnam")

SEED_PRODUCTS = (
    ("VN-TRUNG-NGUYEN-PREMIUM-425", "Trung Nguyên Premium Blend 425g", "Trung Nguyên Premium Blend 425g", "Vietnamese roasted coffee · 425g", "Trung Nguyên", 216969, 1999, 450, 150),
    ("VN-TRUNG-NGUYEN-LEGEND-204", "Trung Nguyên Legend Classic 204g", "Trung Nguyên Legend Classic 204g", "Vietnamese roasted coffee · 204g", "Trung Nguyên", 53000, 999, 350, 100),
    ("VN-BAO-TIN-S3-500", "Bảo Tín Chồn Nâu S3 500g", "Bảo Tín Chồn Nâu S3 500g", "Vietnamese coffee · 500g · per-bag cost is estimated from the bundle price; supplier quote and authenticity evidence required", "Bảo Tín", 112500, 1699, 450, 150),
    ("VN-BAO-TIN-S4-500", "Bảo Tín Chồn Nâu S4 500g", "Bảo Tín Chồn Nâu S4 500g", "Vietnamese coffee · 500g · per-bag cost is estimated from the bundle price; supplier quote and authenticity evidence required", "Bảo Tín", 112500, 1699, 450, 150),
    ("VN-BAO-TIN-S3-S4-1KG", "Bảo Tín S3/S4 bundle 1kg", "Bảo Tín S3/S4 bundle 1kg", "Vietnamese coffee · 1kg bundle · supplier quote and authenticity evidence required", "Bảo Tín", 225000, 2999, 650, 200),
)

DEFAULT_SETTINGS = {
    "vnd_per_usd": ("25000", "DEMO ASSUMPTION ONLY; replace with a dated FX quote before real pricing."),
    "shipping_days_min": ("10", "Configurable staging estimate; not a carrier quote."),
    "shipping_days_max": ("25", "Configurable staging estimate; not a carrier quote."),
    "minimum_margin_cents": ("200", "Minimum estimated margin to enable a staging sale."),
    "tax_estimate_cents": ("0", "Tax is not calculated; set only after tax review."),
}


def feature_enabled():
    return os.environ.get("MAK3DEALS_DROPSHIPPING_STAGING", "0").strip() == "1"


def now_text():
    return datetime.now(timezone.utc).isoformat()


def _schema_statements(is_postgres):
    # String UUIDs avoid SQLite/Postgres autoincrement differences.
    return [
        """CREATE TABLE IF NOT EXISTS vietnam_products (
            sku TEXT PRIMARY KEY, name_en TEXT NOT NULL, name_vi TEXT NOT NULL,
            description TEXT NOT NULL, brand TEXT NOT NULL, supplier_cost_vnd BIGINT NOT NULL,
            retail_usd_cents INTEGER NOT NULL, shipping_estimate_cents INTEGER NOT NULL,
            import_estimate_cents INTEGER NOT NULL, processing_bps INTEGER NOT NULL DEFAULT 300,
            processing_fixed_cents INTEGER NOT NULL DEFAULT 30, supplier_url TEXT NOT NULL DEFAULT '',
            stock_status TEXT NOT NULL DEFAULT 'unknown', compliance_status TEXT NOT NULL DEFAULT 'pending',
            compliance_evidence_url TEXT NOT NULL DEFAULT '', compliance_notes TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS vietnam_settings (
            setting_key TEXT PRIMARY KEY, setting_value TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS vietnam_supplier_checks (
            check_id TEXT PRIMARY KEY, sku TEXT NOT NULL, prior_cost_vnd BIGINT NOT NULL,
            current_cost_vnd BIGINT NOT NULL, stock_status TEXT NOT NULL,
            source_url TEXT NOT NULL DEFAULT '', operator_note TEXT NOT NULL DEFAULT '', checked_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS vietnam_orders (
            order_token TEXT PRIMARY KEY, created_at TEXT NOT NULL, customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL, destination TEXT NOT NULL, order_status TEXT NOT NULL,
            payment_status TEXT NOT NULL, refund_status TEXT NOT NULL DEFAULT 'none',
            fx_vnd_per_usd TEXT NOT NULL, subtotal_usd_cents INTEGER NOT NULL,
            estimated_total_cost_cents INTEGER NOT NULL, projected_profit_cents INTEGER NOT NULL,
            shipping_days_min INTEGER NOT NULL, shipping_days_max INTEGER NOT NULL,
            tracking_number TEXT NOT NULL DEFAULT '', actual_profit_cents INTEGER, reconciled_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS vietnam_order_items (
            order_token TEXT NOT NULL, sku TEXT NOT NULL, product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL, supplier_cost_vnd BIGINT NOT NULL,
            retail_usd_cents INTEGER NOT NULL, supplier_cost_usd_cents INTEGER NOT NULL,
            shipping_cents INTEGER NOT NULL, import_cents INTEGER NOT NULL,
            processing_cents INTEGER NOT NULL, tax_estimate_cents INTEGER NOT NULL DEFAULT 0,
            projected_profit_cents INTEGER NOT NULL,
            PRIMARY KEY (order_token, sku))""",
        """CREATE TABLE IF NOT EXISTS vietnam_order_events (
            event_id TEXT PRIMARY KEY, order_token TEXT NOT NULL, event_type TEXT NOT NULL,
            customer_message TEXT NOT NULL, created_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS vietnam_purchase_requests (
            request_id TEXT PRIMARY KEY, order_token TEXT NOT NULL, sku TEXT NOT NULL,
            supplier_url TEXT NOT NULL, quoted_cost_vnd BIGINT NOT NULL,
            request_status TEXT NOT NULL DEFAULT 'manual_review', created_at TEXT NOT NULL)""",
        """CREATE TABLE IF NOT EXISTS vietnam_refund_requests (
            request_id TEXT PRIMARY KEY, order_token TEXT NOT NULL,
            reason TEXT NOT NULL, request_status TEXT NOT NULL DEFAULT 'pending_review',
            created_at TEXT NOT NULL, reviewed_at TEXT NOT NULL DEFAULT '')""",
        "CREATE INDEX IF NOT EXISTS idx_vietnam_orders_created ON vietnam_orders (created_at DESC)",
        "CREATE INDEX IF NOT EXISTS idx_vietnam_events_order ON vietnam_order_events (order_token, created_at)",
        "CREATE INDEX IF NOT EXISTS idx_vietnam_purchase_order ON vietnam_purchase_requests (order_token, request_status)",
    ]


def ensure_schema(database):
    for statement in _schema_statements(getattr(database, "is_postgres", False)):
        database.execute(statement)
    stamp = now_text()
    database.executemany(
        "INSERT INTO vietnam_products (sku,name_en,name_vi,description,brand,supplier_cost_vnd,retail_usd_cents,shipping_estimate_cents,import_estimate_cents,processing_bps,processing_fixed_cents,supplier_url,stock_status,compliance_status,compliance_evidence_url,compliance_notes,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,'','unknown','pending','','Awaiting supplier source, stock check, authenticity and import-compliance evidence.',?) ON CONFLICT(sku) DO NOTHING",
        [(*product, 300, 30, stamp) for product in SEED_PRODUCTS],
    )
    for key, (value, note) in DEFAULT_SETTINGS.items():
        database.execute(
            "INSERT INTO vietnam_settings (setting_key,setting_value,note,updated_at) VALUES (?,?,?,?) ON CONFLICT(setting_key) DO NOTHING",
            (key, value, note, stamp),
        )
    database.commit()


def _settings(database):
    rows = database.execute("SELECT setting_key,setting_value,note FROM vietnam_settings").fetchall()
    result = {row["setting_key"]: {"value": row["setting_value"], "note": row["note"]} for row in rows}
    return {key: result.get(key, {"value": value, "note": note}) for key, (value, note) in DEFAULT_SETTINGS.items()}


def _as_int(value, minimum=0, maximum=100000000):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError("Enter a whole number.")
    if parsed < minimum or parsed > maximum:
        raise ValueError(f"Value must be between {minimum} and {maximum}.")
    return parsed


def _https_url(value):
    value = (value or "").strip()
    parsed = urlparse(value)
    return value if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password else ""


def _money_cents(value):
    try:
        amount = Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except Exception as exc:
        raise ValueError("Enter a valid USD amount.") from exc
    if amount < 0 or amount > Decimal("100000"):
        raise ValueError("USD amount is outside the allowed range.")
    return int(amount * 100)


def _fmt(cents):
    return f"${int(cents or 0) / 100:,.2f}"


def _product_economics(product, fx, settings=None):
    fx_decimal = Decimal(str(fx))
    if fx_decimal <= 0:
        fx_decimal = Decimal("25000")
    supplier_usd = int((Decimal(product["supplier_cost_vnd"]) * 100 / fx_decimal).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    processing = int((Decimal(product["retail_usd_cents"]) * product["processing_bps"] / 10000).quantize(Decimal("1"), rounding=ROUND_HALF_UP)) + product["processing_fixed_cents"]
    tax = int(settings["tax_estimate_cents"]["value"]) if settings else 0
    total_cost = supplier_usd + product["shipping_estimate_cents"] + product["import_estimate_cents"] + processing + tax
    margin = product["retail_usd_cents"] - total_cost
    return {"supplier_usd_cents": supplier_usd, "processing_cents": processing, "tax_estimate_cents": tax, "total_cost_cents": total_cost, "projected_profit_cents": margin}


def _sale_blockers(product, economics, settings):
    blockers = []
    if product["stock_status"] != "available":
        blockers.append("Supplier stock is not confirmed available.")
    if product["compliance_status"] != "approved":
        blockers.append("Product compliance approval is pending.")
    if not _https_url(product["supplier_url"]):
        blockers.append("A verified supplier product URL is not configured.")
    minimum = int(settings["minimum_margin_cents"]["value"])
    if economics["projected_profit_cents"] < minimum:
        blockers.append("Estimated margin is below the configured minimum after all modeled costs.")
    return blockers


def _add_event(database, token, event_type, message):
    database.execute(
        "INSERT INTO vietnam_order_events (event_id,order_token,event_type,customer_message,created_at) VALUES (?,?,?,?,?)",
        (secrets.token_urlsafe(16), token, event_type, message, now_text()),
    )


def _require_csrf():
    supplied = request.form.get("_csrf", "")
    expected = session.get("_csrf_token", "")
    return bool(supplied and expected and hmac.compare_digest(supplied, expected))


@bp.before_request
def _staging_gate():
    if not feature_enabled():
        abort(404)
    if request.method == "POST" and not _require_csrf():
        abort(400, description="Form expired. Reload and try again.")


@bp.app_context_processor
def _vietnam_context():
    return {"vn_csrf_token": lambda: session.setdefault("_csrf_token", secrets.token_urlsafe(32)), "vietnam_enabled": feature_enabled()}


@bp.route("")
@bp.route("/")
def storefront():
    database = current_app.extensions["vietnam_db"]()
    settings = _settings(database)
    fx = settings["vnd_per_usd"]["value"]
    products = database.execute("SELECT * FROM vietnam_products ORDER BY sku").fetchall()
    cards = []
    for product in products:
        economics = _product_economics(product, fx, settings)
        cards.append({"product": product, "economics": economics, "blockers": _sale_blockers(product, economics, settings)})
    cart = session.get("vn_cart", {})
    return render_template("vietnam/storefront.html", cards=cards, fx=fx, cart_count=sum(cart.values()))


@bp.route("/cart")
def cart_page():
    database = current_app.extensions["vietnam_db"]()
    settings = _settings(database)
    fx = settings["vnd_per_usd"]["value"]
    cart = session.get("vn_cart", {})
    lines, subtotal = [], 0
    for sku, quantity in cart.items():
        product = database.execute("SELECT * FROM vietnam_products WHERE sku=?", (sku,)).fetchone()
        if not product:
            continue
        economics = _product_economics(product, fx, settings)
        lines.append({"product": product, "quantity": quantity, "economics": economics, "blockers": _sale_blockers(product, economics, settings)})
        subtotal += product["retail_usd_cents"] * quantity
    return render_template("vietnam/cart.html", lines=lines, subtotal_cents=subtotal)


@bp.post("/cart/add/<sku>")
def add_to_cart(sku):
    database = current_app.extensions["vietnam_db"]()
    settings = _settings(database)
    product = database.execute("SELECT * FROM vietnam_products WHERE sku=?", (sku,)).fetchone()
    if not product:
        abort(404)
    blockers = _sale_blockers(product, _product_economics(product, settings["vnd_per_usd"]["value"], settings), settings)
    if blockers:
        flash("This product cannot be ordered yet: " + " ".join(blockers), "error")
    else:
        cart = session.get("vn_cart", {})
        cart[sku] = min(10, int(cart.get(sku, 0)) + 1)
        session["vn_cart"] = cart
        flash("Added to your staging cart. Checkout is simulated only.", "success")
    return redirect(url_for("vietnam.storefront"))


@bp.post("/cart/remove/<sku>")
def remove_from_cart(sku):
    cart = session.get("vn_cart", {})
    cart.pop(sku, None)
    session["vn_cart"] = cart
    return redirect(url_for("vietnam.cart_page"))


@bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    database = current_app.extensions["vietnam_db"]()
    cart = session.get("vn_cart", {})
    if not cart:
        return redirect(url_for("vietnam.cart_page"))
    if request.method == "GET":
        return render_template("vietnam/checkout.html", error=None)
    name = request.form.get("customer_name", "").strip()[:100]
    email = request.form.get("customer_email", "").strip().lower()[:160]
    destination = request.form.get("destination", "").strip()[:100]
    if not name or not email.endswith(".test") or not destination:
        return render_template("vietnam/checkout.html", error="Simulation checkout requires a name, destination, and a test-only email ending in .test."), 400
    settings = _settings(database)
    fx = Decimal(settings["vnd_per_usd"]["value"])
    if fx <= 0:
        return render_template("vietnam/checkout.html", error="Configure a positive demo exchange rate first."), 400
    products = []
    subtotal = total_cost = profit = 0
    for sku, quantity in cart.items():
        product = database.execute("SELECT * FROM vietnam_products WHERE sku=?", (sku,)).fetchone()
        if not product:
            return render_template("vietnam/checkout.html", error="A cart product no longer exists."), 409
        economics = _product_economics(product, fx, settings)
        blockers = _sale_blockers(product, economics, settings)
        if blockers:
            return render_template("vietnam/checkout.html", error="Order blocked: " + " ".join(blockers)), 409
        products.append((product, quantity, economics))
        subtotal += product["retail_usd_cents"] * quantity
        total_cost += economics["total_cost_cents"] * quantity
        profit += economics["projected_profit_cents"] * quantity
    token = secrets.token_urlsafe(24)
    minimum_days = int(settings["shipping_days_min"]["value"])
    maximum_days = int(settings["shipping_days_max"]["value"])
    database.execute(
        "INSERT INTO vietnam_orders (order_token,created_at,customer_name,customer_email,destination,order_status,payment_status,refund_status,fx_vnd_per_usd,subtotal_usd_cents,estimated_total_cost_cents,projected_profit_cents,shipping_days_min,shipping_days_max) VALUES (?,?,?,?,?,'payment_verified_simulated','simulation_only_no_charge','none',?,?,?,?,?,?)",
        (token, now_text(), name, email, destination, str(fx), subtotal, total_cost, profit, minimum_days, maximum_days),
    )
    for product, quantity, economics in products:
        database.execute(
            "INSERT INTO vietnam_order_items (order_token,sku,product_name,quantity,supplier_cost_vnd,retail_usd_cents,supplier_cost_usd_cents,shipping_cents,import_cents,processing_cents,tax_estimate_cents,projected_profit_cents) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (token, product["sku"], product["name_en"], quantity, product["supplier_cost_vnd"], product["retail_usd_cents"], economics["supplier_usd_cents"], product["shipping_estimate_cents"], product["import_estimate_cents"], economics["processing_cents"], economics["tax_estimate_cents"], economics["projected_profit_cents"] * quantity),
        )
    _add_event(database, token, "simulation_created", "Demo order created; no payment was collected.")
    database.commit()
    session["vn_cart"] = {}
    return redirect(url_for("vietnam.track_order", token=token))


@bp.route("/track", methods=["GET", "POST"])
def track_lookup():
    if request.method == "POST":
        token = request.form.get("order_token", "").strip()
        return redirect(url_for("vietnam.track_order", token=token))
    return render_template("vietnam/track_lookup.html")


@bp.get("/orders/<token>")
def track_order(token):
    database = current_app.extensions["vietnam_db"]()
    order = database.execute("SELECT * FROM vietnam_orders WHERE order_token=?", (token,)).fetchone()
    if not order:
        abort(404)
    items = database.execute("SELECT * FROM vietnam_order_items WHERE order_token=? ORDER BY sku", (token,)).fetchall()
    events = database.execute("SELECT * FROM vietnam_order_events WHERE order_token=? ORDER BY created_at,event_id", (token,)).fetchall()
    refunds = database.execute("SELECT * FROM vietnam_refund_requests WHERE order_token=? ORDER BY created_at DESC", (token,)).fetchall()
    requests = database.execute("SELECT * FROM vietnam_purchase_requests WHERE order_token=? ORDER BY created_at DESC", (token,)).fetchall()
    return render_template("vietnam/tracking.html", order=order, items=items, events=events, refunds=refunds, purchase_requests=requests)


@bp.post("/orders/<token>/refund")
def request_refund(token):
    database = current_app.extensions["vietnam_db"]()
    order = database.execute("SELECT * FROM vietnam_orders WHERE order_token=?", (token,)).fetchone()
    if not order:
        abort(404)
    if order["refund_status"] != "none" or order["order_status"] in {"cancelled_simulated", "delivered_simulated"}:
        flash("A new cancellation or refund request is not available for this order.", "error")
        return redirect(url_for("vietnam.track_order", token=token))
    reason = request.form.get("reason", "").strip()[:300]
    if not reason:
        flash("Please enter a cancellation or refund reason.", "error")
        return redirect(url_for("vietnam.track_order", token=token))
    request_id = secrets.token_urlsafe(16)
    database.execute("INSERT INTO vietnam_refund_requests (request_id,order_token,reason,request_status,created_at) VALUES (?,?,?,'pending_review',?)", (request_id, token, reason, now_text()))
    database.execute("UPDATE vietnam_orders SET refund_status='requested' WHERE order_token=?", (token,))
    _add_event(database, token, "refund_requested", "Cancellation/refund request recorded for partner review; no money moved.")
    database.commit()
    flash("Request recorded for partner review. No payment was collected or refunded.", "success")
    return redirect(url_for("vietnam.track_order", token=token))


def _partner_required():
    if not session.get("vn_partner_authenticated"):
        return redirect(url_for("vietnam.partner_login", next=request.path))
    if not os.environ.get("MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN", "").strip():
        abort(503, description="Set a separate staging partner token before enabling this dashboard.")
    return None


@bp.route("/partner/login", methods=["GET", "POST"])
def partner_login():
    if not os.environ.get("MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN", "").strip():
        abort(503, description="Partner dashboard is locked until a staging token is configured.")
    error = None
    if request.method == "POST":
        supplied = request.form.get("partner_token", "")
        expected = os.environ["MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN"]
        if hmac.compare_digest(expected, supplied):
            session["vn_partner_authenticated"] = True
            return redirect(url_for("vietnam.partner_dashboard"))
        error = "Partner token not recognized."
    return render_template("vietnam/partner_login.html", error=error)


@bp.post("/partner/logout")
def partner_logout():
    session.pop("vn_partner_authenticated", None)
    return redirect(url_for("vietnam.storefront"))


@bp.get("/partner")
def partner_dashboard():
    required = _partner_required()
    if required:
        return required
    database = current_app.extensions["vietnam_db"]()
    settings = _settings(database)
    fx = settings["vnd_per_usd"]["value"]
    products = database.execute("SELECT * FROM vietnam_products ORDER BY sku").fetchall()
    product_rows = [{"product": p, "economics": _product_economics(p, fx, settings), "blockers": _sale_blockers(p, _product_economics(p, fx, settings), settings)} for p in products]
    supplier_checks = database.execute("SELECT * FROM vietnam_supplier_checks ORDER BY checked_at DESC LIMIT 100").fetchall()
    orders = database.execute("SELECT * FROM vietnam_orders ORDER BY created_at DESC LIMIT 50").fetchall()
    purchase_requests = database.execute("SELECT * FROM vietnam_purchase_requests ORDER BY created_at DESC LIMIT 100").fetchall()
    refund_rows = database.execute("SELECT * FROM vietnam_refund_requests ORDER BY created_at DESC LIMIT 50").fetchall()
    return render_template("vietnam/partner.html", products=product_rows, supplier_checks=supplier_checks, orders=orders, purchase_requests=purchase_requests, refunds=refund_rows, settings=settings, fmt=_fmt)


@bp.post("/partner/products/<sku>")
def update_product(sku):
    required = _partner_required()
    if required:
        return required
    database = current_app.extensions["vietnam_db"]()
    product = database.execute("SELECT * FROM vietnam_products WHERE sku=?", (sku,)).fetchone()
    if not product:
        abort(404)
    try:
        cost = _as_int(request.form.get("supplier_cost_vnd"), 1, 1000000000)
        retail = _money_cents(request.form.get("retail_usd"))
        shipping = _money_cents(request.form.get("shipping_usd"))
        import_cost = _money_cents(request.form.get("import_usd"))
        supplier_url = request.form.get("supplier_url", "").strip()
        if supplier_url and not _https_url(supplier_url):
            raise ValueError("Supplier source must be an HTTPS URL.")
        stock = request.form.get("stock_status", "unknown")
        if stock not in {"unknown", "available", "unavailable"}:
            raise ValueError("Invalid supplier availability.")
        compliance = request.form.get("compliance_status", "pending")
        evidence = request.form.get("compliance_evidence_url", "").strip()
        notes = request.form.get("compliance_notes", "").strip()[:500]
        supplier_note = request.form.get("supplier_check_note", "").strip()[:400]
        if compliance not in {"pending", "approved", "rejected"}:
            raise ValueError("Invalid compliance status.")
        if compliance == "approved" and (not _https_url(evidence) or len(notes) < 12):
            raise ValueError("Compliance approval requires an HTTPS evidence link and a specific review note.")
        database.execute("UPDATE vietnam_products SET supplier_cost_vnd=?,retail_usd_cents=?,shipping_estimate_cents=?,import_estimate_cents=?,supplier_url=?,stock_status=?,compliance_status=?,compliance_evidence_url=?,compliance_notes=?,updated_at=? WHERE sku=?", (cost, retail, shipping, import_cost, supplier_url, stock, compliance, evidence, notes, now_text(), sku))
        database.execute("INSERT INTO vietnam_supplier_checks (check_id,sku,prior_cost_vnd,current_cost_vnd,stock_status,source_url,operator_note,checked_at) VALUES (?,?,?,?,?,?,?,?)", (secrets.token_urlsafe(16), sku, product["supplier_cost_vnd"], cost, stock, supplier_url, supplier_note, now_text()))
        flash("Product staging data saved. Recheck supplier quote and compliance before any real sale.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    database.commit()
    return redirect(url_for("vietnam.partner_dashboard") + f"#product-{sku}")


@bp.post("/partner/settings")
def update_settings():
    required = _partner_required()
    if required:
        return required
    database = current_app.extensions["vietnam_db"]()
    try:
        fx = Decimal(request.form.get("vnd_per_usd", "0"))
        if fx <= 0 or fx > 1000000:
            raise ValueError("VND per USD must be a positive demo rate.")
        minimum = _as_int(request.form.get("minimum_margin_cents"), 0, 10000000)
        days_min = _as_int(request.form.get("shipping_days_min"), 1, 365)
        days_max = _as_int(request.form.get("shipping_days_max"), days_min, 730)
        tax = _money_cents(request.form.get("tax_estimate_usd"))
        values = {"vnd_per_usd": (str(fx), "Operator-configured staging FX assumption; not a live quote."), "minimum_margin_cents": (str(minimum), "Minimum estimated profit threshold in cents."), "shipping_days_min": (str(days_min), "Staging estimate, not a carrier commitment."), "shipping_days_max": (str(days_max), "Staging estimate, not a carrier commitment."), "tax_estimate_cents": (str(tax), "Placeholder only; tax settings require tax review.")}
        for key, (value, note) in values.items():
            database.execute("INSERT INTO vietnam_settings (setting_key,setting_value,note,updated_at) VALUES (?,?,?,?) ON CONFLICT(setting_key) DO UPDATE SET setting_value=excluded.setting_value,note=excluded.note,updated_at=excluded.updated_at", (key, value, note, now_text()))
        flash("Staging assumptions updated; no live supplier or tax service is connected.", "success")
    except (ValueError, ArithmeticError) as exc:
        flash(str(exc), "error")
    database.commit()
    return redirect(url_for("vietnam.partner_dashboard") + "#settings")


@bp.post("/partner/orders/<token>/purchase-request")
def generate_purchase_request(token):
    required = _partner_required()
    if required:
        return required
    database = current_app.extensions["vietnam_db"]()
    order = database.execute("SELECT * FROM vietnam_orders WHERE order_token=?", (token,)).fetchone()
    if not order:
        abort(404)
    if order["payment_status"] != "simulation_only_no_charge":
        abort(409)
    settings = _settings(database)
    items = database.execute("SELECT * FROM vietnam_order_items WHERE order_token=?", (token,)).fetchall()
    for item in items:
        product = database.execute("SELECT * FROM vietnam_products WHERE sku=?", (item["sku"],)).fetchone()
        economics = _product_economics(product, settings["vnd_per_usd"]["value"], settings)
        if _sale_blockers(product, economics, settings):
            flash("Manual supplier request blocked: availability, compliance, source URL, and margin must still pass.", "error")
            return redirect(url_for("vietnam.partner_dashboard") + "#orders")
        existing = database.execute("SELECT request_id FROM vietnam_purchase_requests WHERE order_token=? AND sku=? AND request_status='manual_review'", (token, item["sku"])).fetchone()
        if not existing:
            database.execute("INSERT INTO vietnam_purchase_requests (request_id,order_token,sku,supplier_url,quoted_cost_vnd,request_status,created_at) VALUES (?,?,?,?,?,'manual_review',?)", (secrets.token_urlsafe(16), token, item["sku"], product["supplier_url"], product["supplier_cost_vnd"], now_text()))
    database.execute("UPDATE vietnam_orders SET order_status='manual_supplier_review' WHERE order_token=?", (token,))
    _add_event(database, token, "manual_supplier_request_ready", "A manual supplier request is ready for human review; it has not been sent.")
    database.commit()
    flash("Manual supplier request prepared. Nothing was sent or purchased.", "success")
    return redirect(url_for("vietnam.partner_dashboard") + "#orders")


@bp.post("/partner/orders/<token>/ship")
def add_tracking(token):
    required = _partner_required()
    if required:
        return required
    tracking = request.form.get("tracking_number", "").strip()[:100]
    if not tracking:
        flash("Enter the tracking number supplied by the human fulfillment partner.", "error")
        return redirect(url_for("vietnam.partner_dashboard") + "#orders")
    database = current_app.extensions["vietnam_db"]()
    order = database.execute("SELECT * FROM vietnam_orders WHERE order_token=?", (token,)).fetchone()
    if not order:
        abort(404)
    if order["order_status"] != "manual_supplier_review":
        flash("Tracking can be recorded after a manual supplier request is prepared.", "error")
        return redirect(url_for("vietnam.partner_dashboard") + "#orders")
    items = database.execute("SELECT * FROM vietnam_order_items WHERE order_token=?", (token,)).fetchall()
    if any((lambda p: not p or p["compliance_status"] != "approved")(database.execute("SELECT * FROM vietnam_products WHERE sku=?", (item["sku"],)).fetchone()) for item in items):
        flash("Shipment blocked because product compliance is not approved.", "error")
        return redirect(url_for("vietnam.partner_dashboard") + "#orders")
    database.execute("UPDATE vietnam_orders SET tracking_number=?,order_status='shipped_simulated' WHERE order_token=?", (tracking, token))
    _add_event(database, token, "tracking_added", "Shipping partner tracking was entered manually.")
    _add_event(database, token, "customer_notice_staged", "A shipment update is ready; external email delivery is disabled.")
    database.commit()
    flash("Tracking saved. A notification was recorded in the order timeline, not emailed.", "success")
    return redirect(url_for("vietnam.partner_dashboard") + "#orders")


@bp.post("/partner/orders/<token>/reconcile")
def reconcile_order(token):
    required = _partner_required()
    if required:
        return required
    database = current_app.extensions["vietnam_db"]()
    order = database.execute("SELECT * FROM vietnam_orders WHERE order_token=?", (token,)).fetchone()
    if not order:
        abort(404)
    items = database.execute("SELECT * FROM vietnam_order_items WHERE order_token=?", (token,)).fetchall()
    actual_cost = 0
    try:
        actual_supplier_vnd = _as_int(request.form.get("actual_supplier_vnd"), 0, 10000000000)
        actual_shipping = _money_cents(request.form.get("actual_shipping_usd"))
        actual_import = _money_cents(request.form.get("actual_import_usd"))
        actual_processing = _money_cents(request.form.get("actual_processing_usd"))
        fx = Decimal(order["fx_vnd_per_usd"])
        actual_cost = int((Decimal(actual_supplier_vnd) * 100 / fx).quantize(Decimal("1"), rounding=ROUND_HALF_UP)) + actual_shipping + actual_import + actual_processing
        actual_profit = order["subtotal_usd_cents"] - actual_cost
        database.execute("UPDATE vietnam_orders SET actual_profit_cents=?,reconciled_at=? WHERE order_token=?", (actual_profit, now_text(), token))
        _add_event(database, token, "profit_reconciled", "Actual cost figures were entered by the operator; verify invoices before relying on this estimate.")
        flash("Staging profit reconciliation saved.", "success")
    except (ValueError, ArithmeticError) as exc:
        flash(str(exc), "error")
    database.commit()
    return redirect(url_for("vietnam.partner_dashboard") + "#orders")


@bp.post("/partner/refunds/<request_id>/review")
def review_refund(request_id):
    required = _partner_required()
    if required:
        return required
    decision = request.form.get("decision", "")
    if decision not in {"approve", "deny"}:
        abort(400)
    database = current_app.extensions["vietnam_db"]()
    refund = database.execute("SELECT * FROM vietnam_refund_requests WHERE request_id=?", (request_id,)).fetchone()
    if not refund:
        abort(404)
    status = "approved_simulated_no_money_moved" if decision == "approve" else "denied"
    database.execute("UPDATE vietnam_refund_requests SET request_status=?,reviewed_at=? WHERE request_id=?", (status, now_text(), request_id))
    database.execute("UPDATE vietnam_orders SET refund_status=?,order_status=? WHERE order_token=?", (status, "cancelled_simulated" if decision == "approve" else "refund_denied", refund["order_token"]))
    _add_event(database, refund["order_token"], "refund_reviewed", "Partner recorded a simulated refund decision; no payment processor was used.")
    database.commit()
    flash("Simulated refund decision saved. No money moved.", "success")
    return redirect(url_for("vietnam.partner_dashboard") + "#refunds")


def register_vietnam(app, database_getter):
    app.extensions["vietnam_db"] = database_getter
    app.register_blueprint(bp)
