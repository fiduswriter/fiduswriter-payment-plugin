"""Tests for the pricing page configuration and the Paddle information view."""

from django.test import TestCase, override_settings

import payment as payment_module

from payment.pricing import DEFAULT_PRICING


class PricingConfigTest(TestCase):
    """The pricing configuration is shipped to the frontend."""

    def tearDown(self):
        # The app config writes into a module-level dictionary, so restore
        # the default for the other tests.
        from base.views import FRONTEND_SETTINGS

        FRONTEND_SETTINGS["PAYMENT_PRICING"] = DEFAULT_PRICING

    def test_default_pricing_is_shipped(self):
        """Without a PAYMENT_PRICING setting the default is used."""
        from base.views import FRONTEND_SETTINGS

        from payment.apps import Config

        Config("payment", payment_module).ready()
        self.assertEqual(FRONTEND_SETTINGS["PAYMENT_PRICING"], DEFAULT_PRICING)

    @override_settings(
        PAYMENT_PRICING={
            "title": "Preise",
            "plans": [{"id": "free", "tier": "Basis", "name": "Kostenlos"}],
        }
    )
    def test_configured_pricing_is_shipped(self):
        """A configured pricing replaces the default."""
        from base.views import FRONTEND_SETTINGS

        from payment.apps import Config

        # The app config reads the setting when it is initialised.
        Config("payment", payment_module).ready()
        self.assertEqual(
            FRONTEND_SETTINGS["PAYMENT_PRICING"]["title"], "Preise"
        )


class PaddleInfoViewTest(TestCase):
    """The Paddle information view does not fail without configuration."""

    def test_not_configured(self):
        """Without the Paddle settings the view reports that it is not set up."""
        response = self.client.post(
            "/api/payment/get_paddle_info/",
            data="{}",
            content_type="application/json",
            headers={"x-requested-with": "XMLHttpRequest"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["configured"])

    @override_settings(
        PADDLE_VENDOR_ID=12345,
        PADDLE_MONTHLY_PLAN_ID=11111,
        PADDLE_SIX_MONTHS_PLAN_ID=22222,
        PADDLE_ANNUAL_PLAN_ID=33333,
    )
    def test_configured(self):
        """With the Paddle settings the view ships the plan ids."""
        response = self.client.post(
            "/api/payment/get_paddle_info/",
            data="{}",
            content_type="application/json",
            headers={"x-requested-with": "XMLHttpRequest"},
        )
        self.assertEqual(response.status_code, 200)
        json = response.json()
        self.assertTrue(json["configured"])
        self.assertEqual(json["vendor_id"], 12345)
        self.assertEqual(json["monthly_plan_id"], 11111)
        self.assertEqual(json["six_months_plan_id"], 22222)
        self.assertEqual(json["annual_plan_id"], 33333)
