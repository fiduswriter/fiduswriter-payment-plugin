from django.apps import AppConfig
from django.conf import settings


class Config(AppConfig):
    name = "payment"
    default_auto_field = "django.db.models.AutoField"

    def ready(self):
        from django.core.signals import setting_changed

        from base.views import FRONTEND_SETTINGS

        from payment.pricing import DEFAULT_PRICING

        def update_pricing_config(setting, value, **kwargs):
            """Keep the shipped config in sync with the live setting."""
            if setting == "PAYMENT_PRICING":
                FRONTEND_SETTINGS["PAYMENT_PRICING"] = (
                    value if value is not None else DEFAULT_PRICING
                )

        setting_changed.connect(
            update_pricing_config,
            dispatch_uid="payment.update_pricing_config",
        )

        FRONTEND_SETTINGS.update(
            {
                "PAYMENT_PRICING": getattr(
                    settings, "PAYMENT_PRICING", DEFAULT_PRICING
                ),
            }
        )

        from payment import signals  # noqa
