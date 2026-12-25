/**
 * The operator-configurable content of the public pricing page.
 *
 * The strings are operator content, not translatable UI chrome: they are
 * rendered exactly as the operator wrote them. Only the fixed chrome around
 * them ("Pricing", "Subscribe now", the button states) is translated.
 */

export interface PricingPlan {
    /** "free", "monthly", "sixmonths" or "annual". */
    id: string
    /** The small label above the plan name. */
    tier: string
    /** The name of the plan. */
    name: string
    /** An optional sub-line below the plan name. */
    description?: string
    /** An optional badge, e.g. "from €3 per month". */
    badge?: string
    /** Whether the card is rendered as the emphasised one. */
    highlight?: boolean
    /** Overrides the price string taken from Paddle. */
    price_label?: string
    /** The list of features. */
    features?: string[]
    /** Overrides the built-in button label. */
    button_label?: string
    /** The order of the plan among its siblings. */
    order?: number
}

export interface PricingConfig {
    /** The page heading. */
    title: string
    /** The free-tier explainer below the heading. */
    intro: string
    /**
     * The call to action on the public page.
     *
     * An empty value means "use the built-in, translated label".
     */
    cta_label: string
    /** The refunds and cancellation text. */
    legal_refund: string
    /** The reseller (merchant of record) text. */
    legal_reseller: string
    /** The link to the terms and conditions. */
    terms_url: string
    /** Whether the promotional illustration is shown. */
    show_illustration?: boolean
    /** The plans. */
    plans: PricingPlan[]
}

/**
 * The English fallback used when the installation does not ship a
 * `PAYMENT_PRICING` setting.
 */
export const DEFAULT_PRICING: PricingConfig = {
    title: "Pricing",
    intro:
        "You can write 2 documents on the Free Plan without any trial period.\n" +
        "If you want to write more documents, you can upgrade your plan below.",
    cta_label: "",
    legal_refund:
        "Refunds and cancellation: Subscriptions can be cancelled at any time. " +
        "If a cancellation took place during the trial period, no charge will be " +
        "made. Thereafter, subscriptions are charged in advance and no refunds " +
        "will be made. See the Terms and Conditions.",
    legal_reseller:
        "Our order process is conducted by our online reseller Paddle.com. " +
        "Paddle.com is the Merchant of Record for all our orders. Paddle " +
        "provides all customer service inquiries and handles returns.",
    terms_url: "/pages/terms/",
    show_illustration: true,
    plans: [
        {
            id: "free",
            tier: "Basic",
            name: "Free Plan",
            description: "",
            badge: "",
            highlight: false,
            price_label: "",
            features: [
                "2 free documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports"
            ],
            button_label: "",
            order: 1
        },
        {
            id: "monthly",
            tier: "Premium",
            name: "Paid Plan",
            description: "",
            badge: "",
            highlight: true,
            price_label: "",
            features: [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports"
            ],
            button_label: "",
            order: 2
        },
        {
            id: "sixmonths",
            tier: "Premium",
            name: "Paid Plan",
            description: "Semiannual payments",
            badge: "",
            highlight: false,
            price_label: "",
            features: [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports"
            ],
            button_label: "",
            order: 3
        },
        {
            id: "annual",
            tier: "Premium",
            name: "Paid Plan",
            description: "Annual payments",
            badge: "",
            highlight: false,
            price_label: "",
            features: [
                "Unlimited documents",
                "Unlimited collaborators",
                "Unlimited bibliography items",
                "Unlimited exports"
            ],
            button_label: "",
            order: 4
        }
    ]
}

/**
 * Read the pricing configuration from the app settings.
 *
 * Falls back to {@link DEFAULT_PRICING} when the setting is missing or
 * incomplete.
 */
export const getPricingConfig = (
    settings: Record<string, unknown> | undefined
): PricingConfig => {
    const config = settings?.PAYMENT_PRICING as
        | Partial<PricingConfig>
        | undefined
    if (!config || !Array.isArray(config.plans) || !config.plans.length) {
        return DEFAULT_PRICING
    }
    return {
        ...DEFAULT_PRICING,
        ...config,
        plans: config.plans.map((plan, index) => ({
            ...DEFAULT_PRICING.plans[0],
            ...plan,
            order: plan.order ?? index + 1
        }))
    }
}
