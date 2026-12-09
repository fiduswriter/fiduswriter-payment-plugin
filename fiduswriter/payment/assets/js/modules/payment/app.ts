import {postJson} from "fwtoolkit"

import {PaymentPage} from "./page"
import {PricingPage} from "./pricing"

/** Load the Paddle.js library. Resolves when the script is available. */
const loadPaddleScript = (): Promise<void> =>
    new Promise((resolve, reject) => {
        const paddleScript = document.createElement("script")
        paddleScript.onload = () => {
            resolve()
        }
        paddleScript.onerror = () => {
            reject(new Error("The Paddle library could not be loaded."))
        }
        document.head.appendChild(paddleScript)
        paddleScript.src = "https://cdn.paddle.com/paddle/paddle.js"
    })

/**
 * Read the price information of a Paddle plan.
 *
 * Resolves with null when Paddle does not know the plan, so that a missing
 * plan does not break the whole page.
 */
const getPlanPrice = (
    planId: string
): Promise<{id: string; price: string; trial?: number} | null> =>
    new Promise(resolve => {
        if (!window.Paddle?.Product?.Prices || !planId) {
            resolve(null)
            return
        }
        try {
            window.Paddle.Product.Prices(planId, response => {
                const recurring = response?.recurring
                if (!recurring) {
                    resolve(null)
                    return
                }
                resolve({
                    id: planId,
                    price: `${recurring.price.gross}`,
                    trial: recurring.subscription?.trial_days
                })
            })
        } catch {
            resolve(null)
        }
    })

export class PaymentApp {
    constructor(app) {
        this.app = app
    }

    init() {
        this.app.routes["payment"] = {
            requireLogin: true,
            open: () => new PaymentPage(this.app.config)
        }
        this.app.routes["pricing"] = {
            open: () => new PricingPage(this.app.config)
        }

        this.app.getPaddleInfo = () => {
            if (this.app.paddleInfo) {
                return Promise.resolve()
            }
            return (
                window.Paddle
                    ? Promise.resolve()
                    : loadPaddleScript().catch(() => undefined)
            )
                .then(() => postJson("/api/payment/get_paddle_info/"))
                .then(({json}) => {
                    if (!json || !json.configured) {
                        // Paddle is not configured. The pricing page renders
                        // without prices.
                        this.app.paddleInfo = {}
                        return Promise.resolve()
                    }
                    const monthlyPlanId = json["monthly_plan_id"],
                        sixMonthsPlanId = json["six_months_plan_id"],
                        annualPlanId = json["annual_plan_id"],
                        vendorId = json["vendor_id"]
                    if (json["sandbox"] && window.Paddle?.Environment) {
                        window.Paddle.Environment.set("sandbox")
                    }
                    if (window.Paddle?.Setup) {
                        window.Paddle.Setup({
                            vendor: vendorId
                        })
                    }
                    return Promise.all([
                        getPlanPrice(monthlyPlanId),
                        getPlanPrice(sixMonthsPlanId),
                        getPlanPrice(annualPlanId)
                    ]).then(([monthly, sixmonths, annual]) => {
                        this.app.paddleInfo = {
                            vendorId,
                            monthly,
                            sixmonths,
                            annual
                        }
                        return Promise.resolve()
                    })
                })
                .catch(() => {
                    this.app.paddleInfo = this.app.paddleInfo || {}
                    return Promise.resolve()
                })
        }

        this.app.getSubscription = () => {
            if (this.app.subscription) {
                return Promise.resolve()
            }
            return this.app
                .getPaddleInfo()
                .then(() => postJson("/api/payment/get_subscription_details/"))
                .then(({json}) => {
                    this.app.subscription = json
                    return Promise.resolve()
                })
        }
    }
}
