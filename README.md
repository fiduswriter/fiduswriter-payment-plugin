# fiduswriter-payment-plugin


Installation
------------

1. Sign up with Paddle.com, create plans and register a webhook (the URL is https//YOURWEBSITE.COM/api/payment/webhook/).

2. Enable subscription for the webhook for these events:

* Subscription Created

* Subscription Updated

* Subscription Cancelled

3. In the configuration.py file, add "payment" to "INSTALLED_APPS"

4. Add these settings to configuration.py:


```python
PADDLE_SANDBOX = True  # Only needed for testing with paddle sandbox.

PADDLE_VENDOR_ID = 547628

PADDLE_MONTHLY_PLAN_ID = 304958

PADDLE_SIX_MONTHS_PLAN_ID = 328473

PADDLE_ANNUAL_PLAN_ID = 232332

PADDLE_PUBLIC_KEY = '''-----BEGIN PUBLIC KEY-----
...
-----END PUBLIC KEY-----'''

PADDLE_API_KEY = '234234a4b...36'
```

The pricing page
----------------

The content of the public pricing page (`/pricing/`) is configurable. The
default is defined in `fiduswriter/payment/pricing.py`; override it in
`configuration.py`:

```python
PAYMENT_PRICING = {
    "title": "Pricing",                        # page heading
    "intro": "You can write 2 documents ...",  # free-tier explainer
    "cta_label": "",                           # CTA on the public page (empty = built-in label)
    "legal_refund": "Refunds and cancellation: ...",
    "legal_reseller": "Our order process is conducted by ... Paddle.com ...",
    "terms_url": "/pages/terms/",
    "show_illustration": True,
    "plans": [
        {
            "id": "free",                      # "free" | "monthly" | "sixmonths" | "annual"
            "tier": "Basic",                   # small label above the plan name
            "name": "Free Plan",
            "description": "",                 # optional sub-line
            "badge": "",                       # e.g. "from €3 per month"
            "highlight": False,                # renders the emphasised card
            "price_label": "",                 # overrides the Paddle price string
            "features": ["2 free documents", "Unlimited collaborators"],
            "button_label": "",                # empty = the built-in per-state label
            "order": 1,
        },
        {
            "id": "monthly",
            "tier": "Premium",
            "name": "Paid Plan",
            "badge": "from €3 per month",
            "highlight": True,
            "features": ["Unlimited documents"],
            "order": 2,
        },
    ],
}
```

The strings above are operator content and are **not translated** — they are
rendered exactly as written. Only the fixed chrome of the page ("Pricing",
"Sign up", "Modify", "Switch", "Resubscribe", "Trial", "days", …) is
translated.

The "free" plan has no Paddle plan id. The paid plans ("monthly",
"sixmonths" and "annual") take their price from Paddle unless the plan
defines a `price_label`.

The page renders even when Paddle is not configured at all; the prices are
then simply missing.

Additional steps if you don't use the Ubuntu Snap
-------------------------------------------------

1. Install `pycryptodome` and `phpserialize`:

    pip install pycryptodome phpserialize

2. Run:

    python manage.py migrate
