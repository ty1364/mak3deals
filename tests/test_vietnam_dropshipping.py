import os
import json
import sqlite3
import tempfile
import time
import unittest
import hmac
import hashlib
from unittest.mock import patch

import app as mak3app
import database as database_module
import vietnam_dropshipping as vietnam_module
from vietnam_dropshipping import _product_economics


class VietnamDropshippingStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "vietnam-stage.sqlite3")
        self.old_database = mak3app.DATABASE
        mak3app.DATABASE = self.database_path
        mak3app.app.config.update(TESTING=True, SECRET_KEY="test-only-vietnam-staging-secret")
        mak3app.app.config.pop("_VIETNAM_SCHEMA_DATABASE", None)
        self.env = patch.dict(os.environ, {
            "MAK3DEALS_DROPSHIPPING_STAGING": "1",
            "MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN": "admin-test-secret-67890",
            "MAK3DEALS_FULFILLMENT_PARTNER_TOKEN": "partner-test-secret-12345",
            "MAK3DEALS_FULFILLMENT_PARTNER_ID": "hoa",
        })
        self.env.start()
        self.client = mak3app.app.test_client()
        self.admin = mak3app.app.test_client()
        self.partner = mak3app.app.test_client()
        self.client.get("/vietnam")

    def tearDown(self):
        self.env.stop()
        mak3app.DATABASE = self.old_database
        mak3app.app.config.pop("_VIETNAM_SCHEMA_DATABASE", None)
        self.temp_dir.cleanup()

    def csrf(self, client):
        client.get("/vietnam")
        with client.session_transaction() as session:
            if "_csrf_token" not in session:
                session["_csrf_token"] = "test-csrf-token"
            return session["_csrf_token"]

    def db_row(self, query, params=()):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        try:
            return connection.execute(query, params).fetchone()
        finally:
            connection.close()

    def test_render_ephemeral_database_requires_both_staging_flags(self):
        with patch.dict(os.environ, {
            "RENDER": "true", "DATABASE_URL": "",
            "MAK3DEALS_DROPSHIPPING_STAGING": "0",
            "MAK3DEALS_ALLOW_EPHEMERAL_SQLITE_STAGING": "1",
        }, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                database_module.connect_database(self.database_path)
        with patch.dict(os.environ, {
            "RENDER": "true", "DATABASE_URL": "",
            "MAK3DEALS_DROPSHIPPING_STAGING": "1",
            "MAK3DEALS_ALLOW_EPHEMERAL_SQLITE_STAGING": "0",
        }, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                database_module.connect_database(self.database_path)
        with patch.dict(os.environ, {
            "RENDER": "true", "DATABASE_URL": "",
            "MAK3DEALS_DROPSHIPPING_STAGING": "1",
            "MAK3DEALS_ALLOW_EPHEMERAL_SQLITE_STAGING": "1",
        }, clear=True):
            connection = database_module.connect_database(self.database_path)
            try:
                self.assertEqual(connection.execute("SELECT 1").fetchone()[0], 1)
            finally:
                connection.close()

    def checkout_data(self, client):
        client.get("/vietnam/checkout")
        with client.session_transaction() as session:
            return {
                "_csrf": session["_csrf_token"],
                "checkout_key": session["vn_checkout_key"],
                "customer_name": "Staging Shopper",
                "customer_email": "shopper@example.test",
                "destination": "Tacoma, WA 98402",
            }

    def login_admin(self, token="admin-test-secret-67890"):
        return self.admin.post("/vietnam/admin/login", data={"_csrf": self.csrf(self.admin), "partner_token": token})

    def login_partner(self, token="partner-test-secret-12345"):
        return self.partner.post("/vietnam/partner/login", data={"_csrf": self.csrf(self.partner), "partner_token": token})

    def approve_demo_product(self, sku="VN-TRUNG-NGUYEN-LEGEND-204", **overrides):
        self.login_admin()
        data = {
            "_csrf": self.csrf(self.admin), "supplier_cost_vnd": "53000", "retail_usd": "9.99",
            "shipping_usd": "3.50", "import_usd": "1.00",
            "supplier_url": "https://supplier.example.test/catalog/legend-204",
            "supplier_check_note": "Test quote source recorded for staging only.",
            "stock_status": "available", "compliance_status": "approved",
            "compliance_evidence_url": "https://evidence.example.test/legend-204",
            "compliance_notes": "Staging evidence reviewed for simulated workflow only.",
            "image_url": "https://images.example.test/legend-204.jpg",
            "image_source_url": "https://supplier.example.test/catalog/legend-204/photo",
            "image_rights_status": "approved",
            "image_rights_evidence_url": "https://evidence.example.test/legend-204-image-license",
        }
        data.update(overrides)
        return self.admin.post(f"/vietnam/admin/products/{sku}", data=data)

    def make_demo_order(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf(self.client)})
        response = self.client.post("/vietnam/checkout", data=self.checkout_data(self.client))
        self.assertEqual(response.status_code, 302)
        return response.headers["Location"].rsplit("/", 1)[-1]

    def test_feature_is_hidden_when_staging_flag_is_off(self):
        with patch.dict(os.environ, {"MAK3DEALS_DROPSHIPPING_STAGING": "0"}):
            self.assertEqual(self.client.get("/vietnam").status_code, 404)

    def test_catalog_is_seeded_but_all_unreviewed_products_are_unavailable(self):
        response = self.client.get("/vietnam")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"NO LIVE SALES", response.data)
        self.assertIn(b"Reference photography", response.data)
        self.assertIn(b"Reference listing price", response.data)
        self.assertNotIn(b"Add to staging bag", response.data)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_products")["n"], 5)
        product = self.db_row("SELECT stock_status,compliance_status,supplier_url FROM vietnam_products LIMIT 1")
        self.assertEqual(product["stock_status"], "unknown")
        self.assertEqual(product["compliance_status"], "pending")
        self.assertEqual(product["supplier_url"], "")

    def test_economics_converts_vnd_and_includes_modeled_costs(self):
        self.client.get("/vietnam")
        product = self.db_row("SELECT * FROM vietnam_products WHERE sku='VN-TRUNG-NGUYEN-LEGEND-204'")
        economics = _product_economics(product, "25000", {"tax_estimate_cents": {"value": "25"}})
        self.assertEqual(economics["supplier_usd_cents"], 212)
        self.assertEqual(economics["processing_cents"], 60)
        self.assertEqual(economics["tax_estimate_cents"], 25)
        self.assertEqual(economics["total_cost_cents"], 212 + 350 + 100 + 60 + 25)
        self.assertEqual(economics["projected_profit_cents"], 999 - economics["total_cost_cents"])

    def test_separate_admin_and_partner_credentials_and_permissions(self):
        self.assertIn(b"not recognized", self.login_partner("admin-test-secret-67890").data)
        self.assertIn(b"not recognized", self.login_admin("partner-test-secret-12345").data)
        self.assertEqual(self.login_partner().status_code, 302)
        self.assertEqual(self.partner.get("/vietnam/admin").status_code, 302)
        response = self.partner.post("/vietnam/admin/settings", data={"_csrf": self.csrf(self.partner)})
        self.assertEqual(response.status_code, 302)

    def test_partner_sees_only_orders_explicitly_assigned_by_admin(self):
        token = self.make_demo_order()
        self.login_partner()
        before = self.partner.get("/vietnam/partner")
        self.assertNotIn(token.encode(), before.data)
        response = self.partner.post(f"/vietnam/partner/orders/{token}/receive", data={"_csrf": self.csrf(self.partner)})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.partner.get("/vietnam/admin").status_code, 302)

        self.login_admin()
        csrf = self.csrf(self.admin)
        self.assertEqual(self.admin.get("/vietnam/admin").status_code, 200)
        self.admin.post(f"/vietnam/admin/orders/{token}/purchase-request", data={"_csrf": csrf})
        self.admin.post(f"/vietnam/admin/orders/{token}/purchase-confirmed", data={"_csrf": csrf})
        assigned = self.admin.post(f"/vietnam/admin/orders/{token}/assign", data={"_csrf": csrf, "partner_id": "hoa"})
        self.assertEqual(assigned.status_code, 302)

        self.login_partner()
        dashboard = self.partner.get("/vietnam/partner")
        self.assertIn(token.encode(), dashboard.data)
        self.assertIn(b"Trung Nguy", dashboard.data)
        self.assertNotIn(b"supplier cost", dashboard.data.lower())
        self.assertNotIn(b"projected profit", dashboard.data.lower())
        received = self.partner.post(f"/vietnam/partner/orders/{token}/receive", data={"_csrf": self.csrf(self.partner), "receipt_note": "Package inspected; no discrepancy in simulation."})
        self.assertEqual(received.status_code, 302)
        shipped = self.partner.post(f"/vietnam/partner/orders/{token}/ship", data={"_csrf": self.csrf(self.partner), "tracking_number": "TEST-TRACK-001"})
        self.assertEqual(shipped.status_code, 302)
        order = self.db_row("SELECT order_status,tracking_number FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(order["order_status"], "international_shipment_dispatched")
        self.assertEqual(order["tracking_number"], "TEST-TRACK-001")
        denied_finance = self.partner.post(f"/vietnam/admin/orders/{token}/reconcile", data={"_csrf": self.csrf(self.partner)})
        self.assertEqual(denied_finance.status_code, 302)

        self.login_admin()
        reconciled = self.admin.post(f"/vietnam/admin/orders/{token}/reconcile", data={
            "_csrf": self.csrf(self.admin), "actual_supplier_vnd": "53000",
            "actual_shipping_usd": "3.50", "actual_import_usd": "1.00", "actual_processing_usd": "0.60",
        })
        self.assertEqual(reconciled.status_code, 302)
        profit = self.db_row("SELECT actual_profit_cents FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(profit["actual_profit_cents"], 277)

        refund_request = self.client.post(f"/vietnam/orders/{token}/refund", data={
            "_csrf": self.csrf(self.client), "reason": "Staging cancellation request",
        })
        self.assertEqual(refund_request.status_code, 302)
        refund = self.db_row("SELECT request_id FROM vietnam_refund_requests WHERE order_token=?", (token,))
        review = self.admin.post(f"/vietnam/admin/refunds/{refund['request_id']}/review", data={
            "_csrf": self.csrf(self.admin), "decision": "approve",
        })
        self.assertEqual(review.status_code, 302)
        final = self.db_row("SELECT refund_status,order_status FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(final["refund_status"], "approved_simulated_no_money_moved")
        self.assertEqual(final["order_status"], "cancelled_simulated")

    def test_checkout_rechecks_stock_margin_and_compliance(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf(self.client)})
        self.approve_demo_product(stock_status="unavailable")
        response = self.client.post("/vietnam/checkout", data=self.checkout_data(self.client))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 0)

    def test_checkout_rechecks_margin_after_cart_creation(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf(self.client)})
        self.approve_demo_product(retail_usd="4.00")
        response = self.client.post("/vietnam/checkout", data=self.checkout_data(self.client))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 0)

    def test_partner_cannot_edit_catalog_or_shipping_financial_assumptions(self):
        self.login_partner()
        response = self.partner.post("/vietnam/admin/products/VN-TRUNG-NGUYEN-LEGEND-204", data={
            "_csrf": self.csrf(self.partner), "supplier_cost_vnd": "1", "retail_usd": "1",
            "shipping_usd": "0", "import_usd": "0", "stock_status": "available",
            "compliance_status": "approved", "compliance_evidence_url": "https://evidence.example.test/x",
            "compliance_notes": "not allowed",
        })
        self.assertEqual(response.status_code, 302)
        product = self.db_row("SELECT supplier_cost_vnd FROM vietnam_products WHERE sku='VN-TRUNG-NGUYEN-LEGEND-204'")
        self.assertEqual(product["supplier_cost_vnd"], 53000)

    def test_stripe_test_checkout_requires_signed_webhook_and_is_idempotent(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf(self.client)})
        form = self.checkout_data(self.client)
        with patch.dict(os.environ, {
            "MAK3DEALS_STRIPE_SECRET_KEY": "sk_test_staging_only",
            "MAK3DEALS_STRIPE_WEBHOOK_SECRET": "whsec_staging_only",
        }), patch.object(vietnam_module, "_create_stripe_checkout_session", return_value=("cs_test_staging", "https://checkout.stripe.com/c/pay/staging")):
            started = self.client.post("/vietnam/checkout", data=form)
            self.assertEqual(started.status_code, 303)
            self.assertEqual(started.location, "https://checkout.stripe.com/c/pay/staging")
            order = self.db_row("SELECT * FROM vietnam_orders WHERE checkout_key=?", (form["checkout_key"],))
            self.assertEqual(order["payment_status"], "stripe_test_pending")
            self.assertEqual(order["order_status"], "awaiting_payment")
            self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 1)

            duplicate_checkout = self.client.post("/vietnam/checkout", data=form)
            self.assertEqual(duplicate_checkout.status_code, 303)
            self.assertEqual(duplicate_checkout.location, started.location)
            self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 1)

            browser_return = self.client.get("/vietnam/checkout/return?session_id=cs_test_staging")
            self.assertEqual(browser_return.status_code, 302)
            self.assertEqual(self.db_row("SELECT payment_status FROM vietnam_orders WHERE order_token=?", (order["order_token"],))["payment_status"], "stripe_test_pending")

            event = {
                "id": "evt_test_paid_001", "type": "checkout.session.completed",
                "data": {"object": {
                    "id": "cs_test_staging", "payment_status": "paid",
                    "metadata": {"order_token": order["order_token"]},
                }},
            }
            payload = json.dumps(event, separators=(",", ":")).encode("utf-8")
            timestamp = str(int(time.time()))
            digest = hmac.new(b"whsec_staging_only", timestamp.encode() + b"." + payload, hashlib.sha256).hexdigest()
            signature = f"t={timestamp},v1={digest}"
            invalid = self.client.post("/vietnam/stripe/webhook", data=payload, headers={"Stripe-Signature": "t=1,v1=bad"})
            self.assertEqual(invalid.status_code, 400)
            verified = self.client.post("/vietnam/stripe/webhook", data=payload, headers={"Stripe-Signature": signature})
            self.assertEqual(verified.status_code, 200)
            duplicate_event = self.client.post("/vietnam/stripe/webhook", data=payload, headers={"Stripe-Signature": signature})
            self.assertEqual(duplicate_event.status_code, 200)
            self.assertTrue(duplicate_event.json["duplicate"])

        paid = self.db_row("SELECT payment_status,order_status FROM vietnam_orders WHERE order_token=?", (order["order_token"],))
        self.assertEqual(paid["payment_status"], "stripe_test_paid")
        self.assertEqual(paid["order_status"], "payment_confirmed")
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_payment_events")["n"], 1)

    def test_checkout_rejects_live_stripe_secret(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf(self.client)})
        with patch.dict(os.environ, {"MAK3DEALS_STRIPE_SECRET_KEY": "sk_live_never_allowed"}):
            response = self.client.post("/vietnam/checkout", data=self.checkout_data(self.client))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 0)


if __name__ == "__main__":
    unittest.main()
