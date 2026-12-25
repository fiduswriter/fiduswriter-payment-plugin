"""The operator-configurable content of the public pricing page.

The strings in :data:`DEFAULT_PRICING` are operator content, not
translatable UI chrome. They are rendered as they are, so an installation can
replace the plan names, features and legal texts without touching the code.
"""

#: The default pricing page configuration.
#:
#: Operators can override this by setting ``PAYMENT_PRICING`` in their
#: ``configuration.py``.
DEFAULT_PRICING = {
    "title": "Pricing",
    "intro": (
        "You can write 2 documents on the Free Plan without any trial period."
        "\n"
        "If you want to write more documents, you can upgrade your plan below."
    ),
    # An empty value means "use the built-in, translated label".
    "cta_label": "",
    "legal_refund": (
        "Refunds and cancellation: Subscriptions can be cancelled at any time. "
        "If a cancellation took place during the trial period, no charge will "
        "be made. Thereafter, subscriptions are charged in advance and no "
        "refunds will be made. See the Terms and Conditions."
    ),
    "legal_reseller": (
        "Our order process is conducted by our online reseller Paddle.com. "
        "Paddle.com is the Merchant of Record for all our orders. Paddle "
        "provides all customer service inquiries and handles returns."
    ),
    "terms_url": "/pages/terms/",
    "show_illustration": True,
    "plans": [
        {
            "id": "free",
            "tier": "Basic",
            "name": "Free Plan",
            "description": "",
            "badge": "",
            "highlight": False,
            "price_label": "",
            "features": [
                "2 free documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports",
            ],
            "button_label": "",
            "order": 1,
        },
        {
            "id": "monthly",
            "tier": "Premium",
            "name": "Paid Plan",
            "description": "",
            "badge": "",
            "highlight": True,
            "price_label": "",
            "features": [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports",
            ],
            "button_label": "",
            "order": 2,
        },
        {
            "id": "sixmonths",
            "tier": "Premium",
            "name": "Paid Plan",
            "description": "Semiannual payments",
            "badge": "",
            "highlight": False,
            "price_label": "",
            "features": [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports",
            ],
            "button_label": "",
            "order": 3,
        },
        {
            "id": "annual",
            "tier": "Premium",
            "name": "Paid Plan",
            "description": "Annual payments",
            "badge": "",
            "highlight": False,
            "price_label": "",
            "features": [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports",
            ],
            "button_label": "",
            "order": 4,
        },
    ],
}

#: The plan ids that map to a Paddle plan.
PADDLE_PLAN_IDS = ("monthly", "sixmonths", "annual")
