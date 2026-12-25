import {ensureCSS} from "fwtoolkit"
import {getPricingConfig} from "./pricing_config"
import {type PaddlePlanInfo, advertisementTemplate} from "./templates"

import {PreloginPage} from "@fiduswriter/frontend"

export class PricingPage extends PreloginPage {
    constructor(config: any) {
        super(config)
        this.title = gettext("Pricing")
    }

    init() {
        ensureCSS([staticUrl("css/payment.css")])
        const pricingConfig = getPricingConfig(this.app.settings)
        this.title = pricingConfig.title || gettext("Pricing")
        // The public page is information only. Paddle may not be configured
        // at all, so a failure must not keep the page from rendering.
        const getPaddleInfo = this.app.getPaddleInfo as () => Promise<unknown>
        return getPaddleInfo()
            .catch(() => undefined)
            .then(() => {
                this.contents = advertisementTemplate({
                    config: pricingConfig,
                    paddleInfo: this.app.paddleInfo as
                        | Record<string, PaddlePlanInfo>
                        | undefined,
                    infoOnly: true
                })
                return super.init()
            })
    }
}
