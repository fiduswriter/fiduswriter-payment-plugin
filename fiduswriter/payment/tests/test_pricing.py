import time
from urllib.parse import urljoin

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from testing.live_server import ChannelsLiveServerTestCase
from testing.selenium_helper import SeleniumHelper

from django.test import override_settings


@override_settings(
    PADDLE_VENDOR_ID=12345,
    PADDLE_MONTHLY_PLAN_ID=11111,
    PADDLE_SIX_MONTHS_PLAN_ID=22222,
    PADDLE_ANNUAL_PLAN_ID=33333,
    PADDLE_API_KEY="test-api-key",
)
class PricingPageTest(SeleniumHelper, ChannelsLiveServerTestCase):
    """The public pricing page."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.base_url = cls.live_server_url
        driver_data = cls.get_drivers(1)
        cls.driver = driver_data["drivers"][0]
        cls.client = driver_data["clients"][0]
        cls.driver.implicitly_wait(driver_data["wait_time"])
        cls.wait_time = driver_data["wait_time"]

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        super().tearDownClass()

    def install_paddle_mock(self):
        self.driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    window.Paddle = {
                        Environment: { set: function() {} },
                        Setup: function() {},
                        Product: {
                            Prices: function(planId, callback) {
                                callback({
                                    recurring: {
                                        price: { gross: '$9.99' },
                                        subscription: { trial_days: 0 }
                                    }
                                });
                            }
                        },
                        Checkout: { open: function() {} }
                    };
                """
            },
        )

    def test_pricing_page_renders(self):
        """The pricing page shows the plan cards and the call to action."""
        self.install_paddle_mock()
        self.driver.get(urljoin(self.base_url, "/pricing/"))
        WebDriverWait(self.driver, self.wait_time).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pricing-guide"))
        )

        # The heading comes from the configuration.
        self.assertEqual(
            self.driver.find_element(
                By.CSS_SELECTOR, ".pricing-guide h1"
            ).text,
            "Pricing",
        )

        # The free plan and the three paid plans are shown.
        boxes = self.driver.find_elements(
            By.CSS_SELECTOR, ".pricing-guide .price-box"
        )
        self.assertEqual(len(boxes), 4)

        # The free plan has no button label on the public page, but the
        # monthly plan does.
        self.assertTrue(
            self.driver.find_element(By.CSS_SELECTOR, ".subscription.monthly")
        )

        # The call to action leads to the subscription page.
        cta = self.driver.find_element(By.CSS_SELECTOR, ".price-cta a")
        self.assertTrue(cta.get_attribute("href").endswith("/payment/"))

    def test_pricing_page_without_paddle(self):
        """The page renders even when Paddle is not configured."""
        # No Paddle mock is installed, so the CDN script is not loaded.
        self.driver.get(urljoin(self.base_url, "/pricing/"))
        WebDriverWait(self.driver, self.wait_time).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pricing-guide"))
        )
        time.sleep(1)
        self.assertTrue(
            self.driver.find_element(By.CSS_SELECTOR, ".pricing-guide h1").text
        )


# The class-level override is what the forked live server sees; the German
# strings here are operator-supplied content, exercising the verbatim
# rendering of PAYMENT_PRICING.
@override_settings(
    PAYMENT_PRICING={
        "title": "Preise",
        "intro": "Eine eigene Einführung.",
        "cta_label": "Abonnieren",
        "legal_refund": "Eigene Rückerstattung.",
        "legal_reseller": "Eigener Händler.",
        "terms_url": "/pages/agb/",
        "plans": [
            {
                "id": "free",
                "tier": "Basis",
                "name": "Kostenlos",
                "features": ["Ein Merkmal"],
                "order": 1,
            },
            {
                "id": "monthly",
                "tier": "Premium",
                "name": "Bezahlt",
                "badge": "ab 3 € pro Monat",
                "highlight": True,
                "features": ["Unbegrenzte Dokumente"],
                "order": 2,
            },
        ],
    }
)
class PricingPageConfigTest(PricingPageTest):
    """The pricing page with an operator-supplied configuration.

    The override lives at class level because the live server runs in a
    forked child process and only sees settings that were already active
    when it forked.
    """

    def test_pricing_page_renders(self):
        """The default-render assertions do not hold for a custom config."""
        self.skipTest("covered by PricingPageTest")

    def test_pricing_page_without_paddle(self):
        self.skipTest("covered by PricingPageTest")

    def test_pricing_page_uses_the_configuration(self):
        """The operator can replace the content of the page."""
        self.install_paddle_mock()
        self.driver.get(urljoin(self.base_url, "/pricing/"))
        WebDriverWait(self.driver, self.wait_time).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".pricing-guide"))
        )

        self.assertEqual(
            self.driver.find_element(
                By.CSS_SELECTOR, ".pricing-guide h1"
            ).text,
            "Preise",
        )
        self.assertIn(
            "Eine eigene Einführung.",
            self.driver.find_element(By.CSS_SELECTOR, ".pricing-guide p").text,
        )
        # Only the configured plans are shown.
        boxes = self.driver.find_elements(
            By.CSS_SELECTOR, ".pricing-guide .price-box"
        )
        self.assertEqual(len(boxes), 2)
        # The badge and the highlighted card are rendered. The badge is
        # upper-cased by CSS, so compare case-insensitively.
        self.assertEqual(
            self.driver.find_element(
                By.CSS_SELECTOR, ".price-badge"
            ).text.lower(),
            "ab 3 € pro monat",
        )
        self.assertTrue(
            self.driver.find_element(By.CSS_SELECTOR, ".price-box.upgrade")
        )
        # The legal texts come from the configuration.
        page = self.driver.find_element(By.CSS_SELECTOR, ".pricing-guide").text
        self.assertIn("Eigene Rückerstattung.", page)
        self.assertIn("Eigener Händler.", page)
        # The call to action uses the configured label.
        self.assertEqual(
            self.driver.find_element(By.CSS_SELECTOR, ".price-cta a").text,
            "Abonnieren",
        )
