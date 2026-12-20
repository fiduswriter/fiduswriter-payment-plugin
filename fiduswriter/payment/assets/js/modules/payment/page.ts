import {baseBodyTemplate} from "@fiduswriter/frontend/common"
import {FeedbackTab} from "@fiduswriter/frontend/feedback"
import {SiteMenu} from "@fiduswriter/frontend/menu"
import {
    Dialog,
    activateWait,
    deactivateWait,
    ensureCSS,
    post,
    setDocTitle,
    whenReady
} from "fwtoolkit"
import {getPricingConfig} from "./pricing_config"
import {advertisementTemplate} from "./templates"

export class PaymentPage {
    constructor({app, user}) {
        this.app = app
        this.user = user
    }

    init() {
        return this.app
            .getSubscription()
            .catch(() => undefined)
            .then(() => {
                ensureCSS([staticUrl("css/payment.css")])
                return whenReady()
            })
            .then(() => {
                this.render()
                const smenu = new SiteMenu(this.app, "payment")
                smenu.init()
            })
    }

    render() {
        const dom = document.createElement("body")
        dom.classList.add("payment")
        const pricingConfig = getPricingConfig(this.app.settings)
        dom.innerHTML = baseBodyTemplate({
            contents: advertisementTemplate({
                config: pricingConfig,
                paddleInfo: this.app.paddleInfo,
                authenticated: Boolean(this.user),
                ...(this.app.subscription || {})
            }),
            user: this.user,
            app: this.app
        })
        document.body = dom
        setDocTitle(gettext("Plan overview"), this.app)
        const feedbackTab = new FeedbackTab(this.app)
        feedbackTab.init()
        this.bind()
    }

    bind() {
        const buttons = document.querySelectorAll<HTMLElement>(
            ".subscription.monthly, .subscription.sixmonths, .subscription.annual"
        )
        buttons.forEach(button => {
            const planId = button.className
                .split(" ")
                .find(name => name !== "subscription" && name !== "current")
            if (!planId) {
                return
            }
            button.addEventListener("click", () => this.handleClick(planId))
        })
    }

    updateSubscriptionInfo() {
        delete this.app.subscription
        activateWait()
        // Wait five seconds, then reload subscription status
        setTimeout(() => {
            deactivateWait()
            this.init()
        }, 5000)
    }

    handleClick(duration) {
        const paddlePlan = this.app.paddleInfo?.[duration]
        if (!paddlePlan) {
            // Paddle is not configured (or the plan is unknown).
            return
        }
        if (
            this.app.subscription.subscribed &&
            !this.app.subscription.subscription_end
        ) {
            if (this.app.subscription.subscribed === duration) {
                const dialog = new Dialog({
                    id: "figure-dialog",
                    title: gettext("Modify subscription"),
                    body: gettext(
                        "Please choose whether to update payment details or to cancel your subscription."
                    ),
                    buttons: [
                        {
                            text: gettext("Update payment details"),
                            classes: "fw-dark",
                            click: () =>
                                window.Paddle.Checkout.open({
                                    override: this.app.subscription.update_url,
                                    successCallback: () =>
                                        this.updateSubscriptionInfo()
                                })
                        },
                        {
                            text: gettext("Cancel subscription"),
                            classes: "fw-dark",
                            click: () =>
                                window.Paddle.Checkout.open({
                                    override: this.app.subscription.cancel_url,
                                    successCallback: () =>
                                        this.updateSubscriptionInfo()
                                })
                        },
                        {
                            type: "cancel"
                        }
                    ]
                })

                dialog.open()
            } else if (this.app.subscription.status === "trialing") {
                const dialog = new Dialog({
                    title: gettext("Plan change not possible"),
                    body: gettext(
                        "Unfortunately it is not possible to switch plans during the trial period."
                    ),
                    buttons: [{type: "close"}]
                })
                dialog.open()
            } else {
                const dialog = new Dialog({
                    id: "figure-dialog",
                    title: gettext("Switch subscription"),
                    body: gettext(
                        "Do you really want to switch your subscription type?"
                    ),
                    buttons: [
                        {
                            text: gettext("Yes"),
                            classes: "fw-dark",
                            click: () =>
                                post("/api/payment/update_subscription/", {
                                    plan_id: paddlePlan.id
                                }).then(() => this.updateSubscriptionInfo())
                        },
                        {
                            type: "cancel"
                        }
                    ]
                })

                dialog.open()
            }
        } else {
            window.Paddle.Checkout.open({
                product: paddlePlan.id,
                email: this.user.emails.find(email => email.primary).address,
                allowQuantity: false,
                passthrough: String(this.user.id),
                successCallback: () => this.updateSubscriptionInfo()
            })
        }
    }
}
