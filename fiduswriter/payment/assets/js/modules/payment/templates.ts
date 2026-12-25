import {escapeText} from "fwtoolkit"

import type {PricingConfig, PricingPlan} from "./pricing_config"

/** The state of the subscription of the current user. */
export interface SubscriptionState {
    subscribed?: string | false
    subscription_end?: string
}

/** The Paddle price information of a paid plan. */
export interface PaddlePlanInfo {
    id: string
    price: string
    trial?: number
}

const buttonLabel = (
    plan: PricingPlan,
    {subscribed, subscription_end}: SubscriptionState,
    infoOnly: boolean
): string => {
    if (plan.button_label) {
        return plan.button_label
    }
    if (infoOnly) {
        return gettext("Default")
    }
    if (subscribed === plan.id) {
        return subscription_end ? gettext("Resubscribe") : gettext("Modify")
    }
    return !subscribed ? gettext("Sign up") : gettext("Switch")
}

/**
 * The pricing page.
 *
 * The plan cards are rendered from the operator configuration; only the
 * fixed chrome around them is translated.
 */
export const advertisementTemplate = ({
    config,
    paddleInfo,
    subscribed,
    subscription_end,
    infoOnly = false,
    authenticated = false
}: {
    config: PricingConfig
    paddleInfo?: Record<string, PaddlePlanInfo>
    subscribed?: string | false
    subscription_end?: string
    infoOnly?: boolean
    authenticated?: boolean
}): string => {
    const state: SubscriptionState = {subscribed, subscription_end}
    const plans = config.plans
        .slice()
        .sort((a, b) => (a.order ?? 0) - (b.order ?? 0))
    return `
<div class="pricing-guide${infoOnly ? " info-only" : ""}">
    <h1>${escapeText(config.title)}</h1>
    <p>
        ${escapeText(config.intro).replace(/\n/g, "<br>")}
    </p>
    <div class="price-boxes">
        ${plans
            .map(plan => {
                // A logged-in user without a subscription is on the free
                // plan; that card shows "current plan" instead of a button.
                const isCurrent =
                    subscribed === plan.id ||
                    (plan.id === "free" && !subscribed && authenticated)
                const label = buttonLabel(plan, state, infoOnly)
                const paddlePlan = paddleInfo?.[plan.id]
                const price = plan.price_label || paddlePlan?.price || ""
                const trial = paddlePlan?.trial
                return `<div class="price-box${plan.highlight ? " upgrade" : ""}${
                    isCurrent ? " current" : ""
                }" data-plan-id="${escapeText(plan.id)}">
                ${plan.badge ? `<div class="price-badge">${escapeText(plan.badge)}</div>` : ""}
                <h3>${escapeText(plan.tier)}</h3>
                <h2>${escapeText(plan.name)}</h2>
                ${plan.description ? `<p class="price-description">${escapeText(plan.description)}</p>` : ""}
                <ul class="fa-ul">
                    ${(plan.features || [])
                        .map(
                            feature =>
                                `<li><i class="fa-li fa fa-check"></i>${escapeText(feature)}</li>`
                        )
                        .join("")}
                </ul>
                <div class="price-offer">
                    ${
                        isCurrent
                            ? `<div class="price-current">${gettext("Current plan")}</div>`
                            : `<button class="subscription ${escapeText(plan.id)}"${infoOnly ? " disabled" : ""}>
                                ${infoOnly ? "" : escapeText(label)}
                                ${price ? escapeText(price) : ""}
                            </button>`
                    }
                    ${trial ? `<div>${gettext("Trial")}: ${trial} ${gettext("days")}</div>` : ""}
                </div>
            </div>`
            })
            .join("")}
    </div>
    ${
        infoOnly
            ? `<div class="price-cta"><a class="fw-button fw-green fw-large" href="/payment/">${escapeText(config.cta_label || gettext("Subscribe now"))}</a></div>`
            : ""
    }
    <p><strong>${gettext("Refunds and cancellation")}</strong>: ${escapeText(config.legal_refund)}</p>
    <p>${escapeText(config.legal_reseller)}</p>
    <p>${gettext("See")} <a href="${escapeText(config.terms_url)}">${gettext("Terms and Conditions")}</a>.</p>
</div>`
}
