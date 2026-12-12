import os
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import app as mak3app
from vietnam_dropshipping import _product_economics


class VietnamDropshippingStagingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "vietnam-stage.sqlite3")
        self.old_database = mak3app.DATABASE
        mak3app.DATABASE = self.database_path
        mak3app.app.config.update(TESTING=True, SECRET_KEY="test-only-vietnam-staging-secret")
        self.env = patch.dict(os.environ, {
            "MAK3DEALS_DROPSHIPPING_STAGING": "1",
            "MAK3DEALS_DROPSHIPPING_ADMIN_TOKEN": "partner-test-secret-67890",
        })
        self.env.start()
        self.client = mak3app.app.test_client()
        self.client.get("/vietnam")  # initializes only the isolated test database

    def tearDown(self):
        self.env.stop()
        mak3app.DATABASE = self.old_database
        self.temp_dir.cleanup()

    def csrf(self):
        with self.client.session_transaction() as session:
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

    def partner_login(self):
        response = self.client.post("/vietnam/partner/login", data={
            "_csrf": self.csrf(), "partner_token": "partner-test-secret-67890",
        })
        self.assertEqual(response.status_code, 302)

    def approve_demo_product(self, sku="VN-TRUNG-NGUYEN-LEGEND-204", **overrides):
        self.partner_login()
        data = {
            "_csrf": self.csrf(), "supplier_cost_vnd": "53000", "retail_usd": "9.99",
            "shipping_usd": "3.50", "import_usd": "1.00",
            "supplier_url": "https://supplier.example.test/catalog/legend-204",
            "supplier_check_note": "Test quote source recorded for staging only.",
            "stock_status": "available", "compliance_status": "approved",
            "compliance_evidence_url": "https://evidence.example.test/legend-204",
            "compliance_notes": "Staging evidence reviewed for simulated workflow only.",
        }
        data.update(overrides)
        return self.client.post(f"/vietnam/partner/products/{sku}", data=data)

    def test_feature_is_hidden_when_staging_flag_is_off(self):
        with patch.dict(os.environ, {"MAK3DEALS_DROPSHIPPING_STAGING": "0"}):
            self.assertEqual(self.client.get("/vietnam").status_code, 404)

    def test_catalog_is_seeded_but_all_unreviewed_products_are_blocked(self):
        response = self.client.get("/vietnam")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"STAGING PREVIEW", response.data)
        self.assertIn(b"PHOTO", response.data)
        self.assertIn(b"proposed retail", response.data.lower())
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_products")["n"], 5)
        product = self.db_row("SELECT stock_status,compliance_status,supplier_url FROM vietnam_products LIMIT 1")
        self.assertEqual(product["stock_status"], "unknown")
        self.assertEqual(product["compliance_status"], "pending")
        self.assertEqual(product["supplier_url"], "")
        self.assertIn(b"Coming after sourcing review", response.data)

    def test_economics_converts_vnd_and_includes_all_modeled_costs(self):
        product = self.db_row("SELECT * FROM vietnam_products WHERE sku='VN-TRUNG-NGUYEN-LEGEND-204'")
        economics = _product_economics(product, "25000", {"tax_estimate_cents": {"value": "25"}})
        self.assertEqual(economics["supplier_usd_cents"], 212)
        self.assertEqual(economics["processing_cents"], 60)
        self.assertEqual(economics["tax_estimate_cents"], 25)
        self.assertEqual(economics["total_cost_cents"], 212 + 350 + 100 + 60 + 25)
        self.assertEqual(economics["projected_profit_cents"], 999 - economics["total_cost_cents"])

    def test_end_to_end_simulated_order_manual_purchase_tracking_refund_and_reconcile(self):
        self.approve_demo_product()
        check = self.db_row("SELECT * FROM vietnam_supplier_checks ORDER BY checked_at DESC LIMIT 1")
        self.assertEqual(check["current_cost_vnd"], 53000)
        self.assertEqual(check["source_url"], "https://supplier.example.test/catalog/legend-204")
        add = self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf()})
        self.assertEqual(add.status_code, 302)
        checkout = self.client.post("/vietnam/checkout", data={
            "_csrf": self.csrf(), "customer_name": "Staging Shopper",
            "customer_email": "shopper@example.test", "destination": "Tacoma, WA 98402",
        })
        self.assertEqual(checkout.status_code, 302)
        track_url = checkout.headers["Location"]
        token = track_url.rsplit("/", 1)[-1]
        order = self.db_row("SELECT * FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(order["payment_status"], "simulation_only_no_charge")
        self.assertEqual(order["order_status"], "payment_verified_simulated")
        self.assertEqual(order["subtotal_usd_cents"], 999)
        self.assertGreater(order["projected_profit_cents"], 0)

        self.partner_login()
        self.client.post(f"/vietnam/partner/orders/{token}/purchase-request", data={"_csrf": self.csrf()})
        request_row = self.db_row("SELECT * FROM vietnam_purchase_requests WHERE order_token=?", (token,))
        self.assertEqual(request_row["request_status"], "manual_review")
        self.assertEqual(request_row["supplier_url"], "https://supplier.example.test/catalog/legend-204")
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_order_events WHERE order_token=?", (token,))["n"], 2)

        self.client.post(f"/vietnam/partner/orders/{token}/ship", data={"_csrf": self.csrf(), "tracking_number": "DEMO-TRACK-001"})
        shipped = self.db_row("SELECT * FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(shipped["tracking_number"], "DEMO-TRACK-001")
        self.assertEqual(shipped["order_status"], "shipped_simulated")
        self.assertIn(b"DEMO-TRACK-001", self.client.get(track_url).data)

        self.client.post(f"/vietnam/partner/orders/{token}/reconcile", data={
            "_csrf": self.csrf(), "actual_supplier_vnd": "53000",
            "actual_shipping_usd": "3.50", "actual_import_usd": "1.00", "actual_processing_usd": "0.60",
        })
        reconciled = self.db_row("SELECT * FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(reconciled["actual_profit_cents"], 277)
        self.assertIsNotNone(reconciled["reconciled_at"])

        self.client.post(f"/vietnam/orders/{token}/refund", data={"_csrf": self.csrf(), "reason": "Demo cancellation request"})
        refund = self.db_row("SELECT * FROM vietnam_refund_requests WHERE order_token=?", (token,))
        self.assertEqual(refund["request_status"], "pending_review")
        self.client.post(f"/vietnam/partner/refunds/{refund['request_id']}/review", data={"_csrf": self.csrf(), "decision": "approve"})
        final = self.db_row("SELECT * FROM vietnam_orders WHERE order_token=?", (token,))
        self.assertEqual(final["refund_status"], "approved_simulated_no_money_moved")
        self.assertIn(b"approved simulated no money moved", self.client.get(track_url).data.lower())

    def test_checkout_rechecks_stock_margin_and_compliance(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf()})
        self.approve_demo_product(stock_status="unavailable")
        response = self.client.post("/vietnam/checkout", data={
            "_csrf": self.csrf(), "customer_name": "Staging Shopper",
            "customer_email": "shopper@example.test", "destination": "Tacoma, WA",
        })
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 0)

    def test_checkout_rechecks_margin_after_cart_creation(self):
        self.approve_demo_product()
        self.client.post("/vietnam/cart/add/VN-TRUNG-NGUYEN-LEGEND-204", data={"_csrf": self.csrf()})
        self.approve_demo_product(retail_usd="4.00")
        response = self.client.post("/vietnam/checkout", data={
            "_csrf": self.csrf(), "customer_name": "Staging Shopper",
            "customer_email": "shopper@example.test", "destination": "Tacoma, WA",
        })
        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.db_row("SELECT COUNT(*) n FROM vietnam_orders")["n"], 0)

    def test_supplier_link_and_compliance_approval_require_evidence(self):
        self.partner_login()
        response = self.client.post("/vietnam/partner/products/VN-TRUNG-NGUYEN-LEGEND-204", data={
            "_csrf": self.csrf(), "supplier_cost_vnd": "53000", "retail_usd": "9.99",
            "shipping_usd": "3.50", "import_usd": "1.00", "supplier_url": "https://supplier.example.test/catalog/legend-204",
            "stock_status": "available", "compliance_status": "approved",
            "compliance_evidence_url": "", "compliance_notes": "ok",
        }, follow_redirects=True)
        product = self.db_row("SELECT compliance_status,supplier_url FROM vietnam_products WHERE sku='VN-TRUNG-NGUYEN-LEGEND-204'")
        self.assertEqual(product["compliance_status"], "pending")
        self.assertEqual(product["supplier_url"], "")
        self.assertIn(b"requires an https evidence link", response.data.lower())

    def test_partner_dashboard_requires_separate_token(self):
        self.client.get("/vietnam/partner")
        login = self.client.post("/vietnam/partner/login", data={"_csrf": self.csrf(), "partner_token": "wrong"})
        self.assertIn(b"not recognized", login.data)
        self.assertEqual(self.client.get("/vietnam/partner").status_code, 302)


if __name__ == "__main__":
    unittest.main()
