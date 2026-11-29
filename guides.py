"""Practical, original shopping guides for Mak3Deals readers.

The guides focus on decisions shoppers can reproduce themselves. They do not
claim retailer relationships, personal testing, or savings that Mak3Deals has
not observed.
"""

GUIDES = [
    {
        "slug": "compare-the-final-price",
        "title": "Compare the price you will actually pay",
        "dek": "A sale sticker is only a starting point. Compare the same item, the same quantity, and the costs and conditions that reach checkout.",
        "category": "Price comparison",
        "sections": [
            ("Match the item before comparing prices", "Start with the manufacturer and model number, then match size, count, color, condition, included accessories, and seller. A marketplace listing for a similar-looking product may be a different model or a different seller. For groceries and household supplies, compare the same net weight or number of usable units. If the package sizes differ, write down both sizes before comparing the sticker prices."),
            ("Build the out-the-door comparison", "For each option, write down the item price, delivery or pickup charge, service fees, and any discount you can actually use. Subtract a coupon only after checking its minimum spend, eligible item, account requirement, and expiration. Taxes depend on the shopper's location and usually are not included in a displayed price, so compare tax treatment consistently. A free-shipping threshold is useful only if the extra items are things you already planned to buy."),
            ("Normalize different package sizes", "When quantities differ, divide the relevant total by the same unit: dollars per ounce, pound, load, diaper, or item. Keep the unit visible in your notes. For a multi-pack with a fixed delivery fee, include the fee before dividing; otherwise a small package can look artificially cheap. Unit price is a comparison aid, not a reason to buy more than you can use."),
            ("Compare conditions, not just totals", "Check whether the lower price requires a loyalty account, a digital coupon, store pickup, a subscription, a trade-in, or a particular payment method. Record the seller and condition too: new, open-box, refurbished, or third-party marketplace. Compare return windows and warranty coverage when they differ. A lower price with a condition you would not accept is not the better option for you."),
            ("Use the worksheet below", "Enter the package price, one-time delivery and service charges, coupon amount applied to that item, and the number of comparable units in the package. The worksheet reports an estimated pre-tax total and price per unit. It does not fetch retailer prices, check coupon eligibility, estimate taxes, or guarantee inventory; confirm those details on the retailer's checkout page."),
        ],
        "show_price_tool": True,
    },
    {
        "slug": "how-to-use-coupon-codes",
        "title": "Use printable, digital, and checkout coupons with fewer surprises",
        "dek": "A coupon is useful when you can identify its source, qualify for its terms, and see the savings applied before payment.",
        "category": "Coupons",
        "sections": [
            ("Identify what kind of coupon you have", "A promo code is typed into a retailer's checkout. A digital store coupon is usually clipped or activated in the retailer's account or app. A printable manufacturer coupon is printed from the manufacturer's or an authorized coupon provider's page and presented under its stated redemption terms. A weekly-ad price may require no code at all. These offers are not interchangeable, so follow the redemption path named by the source."),
            ("Check the complete terms before adding items", "Look for the eligible brand, size, flavor, model, minimum spend, quantity limit, customer type, store region, and end date. Check whether the offer excludes sale items or third-party sellers. A headline such as '$5 off' may apply only to a qualifying bundle or a specific order threshold. If the offer is account-targeted, do not assume another shopper will see it."),
            ("Treat clipping and printing as separate steps", "For a digital offer, sign in to the correct retailer account and confirm the coupon is clipped or activated before checkout. For a printable coupon, use the source's own print control and read its print and redemption limits; avoid copies whose origin or terms are unclear. Save the offer page or note the date you checked it so you can revisit the same terms if the register or checkout rejects it."),
            ("Test the cart before paying", "Enter a code only in the retailer's coupon field, then inspect the order summary. Confirm which items received the discount, whether shipping changed, and whether another promotion was removed. If the discount does not appear, remove the code and review its eligibility rather than assuming the retailer will correct the total later. Never submit an order just to test a coupon."),
            ("Use Mak3Deals as a starting point, not a guarantee", "A code or promotion can change after it is checked, and retailers control redemption. Mak3Deals should show the source, last-checked date, known terms, and end date when those details are available. A printable coupon, digital offer, and code should each link to the page where a shopper can review or redeem it. If no current code is available, that is better information than an invented one."),
        ],
    },
    {
        "slug": "grocery-savings-without-waste",
        "title": "Compare grocery offers without buying food you will waste",
        "dek": "A lower unit price can help, but only when the quantity, expiration, storage, and meals fit your household.",
        "category": "Groceries",
        "sections": [
            ("Compare the same unit", "Grocery packages often differ in net weight, count, or serving size. Divide the price by ounces, pounds, loads, or individual pieces and compare the same unit. For produce sold by weight, estimate the amount you will actually use; for packaged goods, check net weight rather than the package dimensions. A promotion for a larger size is not automatically cheaper per unit."),
            ("Calculate multi-buy promotions carefully", "For 'two for' offers, check whether buying two is required or whether each item receives the advertised price. For buy-one-get-one offers, confirm the eligible products, whether the lower-priced item is discounted, and whether the offer is limited by account or store. Divide the amount you will pay by the quantity you will take home, not by the maximum quantity printed in the ad."),
            ("Include digital-coupon steps", "A store loyalty price may appear automatically, while a digital coupon may require a signed-in account and an explicit clip action. Check the participating store, purchase limit, and whether the coupon stacks with the shelf promotion. At checkout, verify the discount appears on the receipt before treating it as part of the final price."),
            ("Plan quantity around use and storage", "Before buying a larger pack, check the use-by date, freezer or pantry space, and how many portions your household can realistically use. Perishable food that is discarded has no savings value. A smaller package at a slightly higher unit price can be the sensible choice when it prevents waste or fits the meal plan."),
            ("Keep local offers local", "Weekly ads and digital prices can depend on the selected store or region. Check the store named on the retailer page, the offer's validity dates, and whether the item is available for the trip you plan to make. A price observed for one store should not be presented as a nationwide price without evidence that it applies nationwide."),
        ],
    },
    {
        "slug": "how-mak3deals-checks-offers",
        "title": "How a Mak3Deals offer is sourced and kept current",
        "dek": "A practical explanation of what belongs on a product card, what belongs on a retailer link-out, and when an offer should come down.",
        "category": "Mak3Deals process",
        "sections": [
            ("Product inventory and editorial picks are different", "A product-feed card represents an individual item supplied through an authorized source. It can show a product photo, current price, merchant, availability, direct tracked destination where authorized, and the time the source was checked. A retailer's general sale page is not an individual product deal. An editorial pick instead summarizes a promotion and sends the reader to the retailer to review the current offer."),
            ("Show a discount only when its basis is supported", "A numerical savings claim needs a current price and a supported comparison price or explicit offer terms from a source that permits the use. The arithmetic should be calculated from those values, not typed in as marketing copy. If a product has a current price but no supported comparison price, it can be listed as a regular-price product without a crossed-out price or sale badge."),
            ("Make the date and conditions useful", "A reader needs to know when an offer was checked and, when the source states one, its end date. Store region, membership, coupon clipping, quantity limits, and eligible products belong near the offer when they affect redemption. 'Good through' should reflect the retailer's stated date; it should not be inferred from an ad cycle or left blank when the offer is known to expire."),
            ("Use only assets the source allows", "Product images and descriptions are not automatically free to republish because they appear on a public retailer page. Use images and product fields only when the feed, API, or written terms grant that use. When those rights are not available, use an original short summary and a link to the retailer rather than copying its photo or catalog description."),
            ("Recheck, retire, and correct", "A source timestamp records when a check happened; it is not a promise that a price will remain. An expired offer should be retired, and a failed refresh should not erase a previously valid catalog record unless the source provides a reliable reason to remove it. Readers should be able to report a stale price or broken destination so an editor can recheck the source and correct or remove the listing."),
            ("Disclose the relationship accurately", "A link is an affiliate link only when an approved tracking relationship is actually attached. Paid advertisements, affiliate links, and Mak3Deals house messages are different things and should be labeled accordingly. Retailers control final price, inventory, shipping, coupon acceptance, and checkout terms."),
        ],
    },
    {
        "slug": "compare-pickup-and-delivery-costs",
        "title": "Compare store pickup and delivery by the full cost",
        "dek": "A lower shelf price can disappear after fees, a minimum order, or an extra trip. Use the same total-cost method for each fulfillment option.",
        "category": "Checkout planning",
        "sections": [
            ("Start with the same basket", "Write down the items, quantities, and package sizes you intend to buy. Compare the same basket across pickup and delivery; otherwise a lower total may only reflect a missing item or a smaller size. If one retailer substitutes a different brand or pack size, treat it as a different option and recalculate. Do not include items you would not otherwise buy just to make one fulfillment method look cheaper."),
            ("Add every charge shown before payment", "For each option, record item prices, delivery or service fees, small-order charges, and any pickup fee. Include a tip only when the checkout asks for one and keep it separate from mandatory fees so the comparison is clear. Taxes can vary by location and item, so use the checkout estimate for the address or store you actually plan to use. A displayed subtotal is not the final total."),
            ("Test a minimum-order threshold", "Some services waive a fee after a minimum spend. Calculate the exact additional amount needed, then ask whether you would buy those added items anyway. If you add an unnecessary item only to cross a threshold, compare the new basket total with the original fee instead. The lower fee does not automatically mean the order costs less overall."),
            ("Include the cost of a separate trip", "Pickup can require travel, parking, or a second stop. Estimate the extra distance and time using your own circumstances rather than assuming every shopper has the same cost. If you are already making the trip, the incremental cost may be small; a dedicated trip for one item may change the result. Delivery can also save time, but availability windows and missed-delivery rules matter."),
            ("Check substitutions, returns, and timing", "Before placing an order, review the substitution setting, cancellation cutoff, return method, and promised window. A substitute may change the unit price or the item you meant to buy. Confirm whether a pickup order can be delayed and whether delivery requires someone to be present. Choose the method that fits the actual item and schedule, not just the first number on the screen."),
            ("Keep a reusable comparison note", "Save the store, basket, fulfillment method, checkout date, estimated fees, and final receipt total. That record helps you compare the next order without relying on memory, but it is not a promise that the same fee or stock will be available later. Confirm the current terms again before checkout because retailers can change service areas, thresholds, and fees."),
        ],
    },
    {
        "slug": "check-membership-and-subscription-prices",
        "title": "Check membership and subscription prices beyond the first order",
        "dek": "A welcome price is only one part of a purchase. Compare renewal timing, recurring charges, cancellation steps, and the items you will actually use.",
        "category": "Purchase planning",
        "sections": [
            ("Separate the introductory price from the renewal", "Write down the price due today, the amount and frequency of the next charge, and the date the introductory period ends. If the checkout does not show those details clearly, pause and open the retailer's terms before submitting payment. A low first shipment can be followed by a full-price renewal, multiple shipments, or a membership charge that changes the total cost."),
            ("Calculate the cost over the period you expect to use it", "Add every scheduled charge in that period, plus shipping and service fees, then divide by the number of units you expect to consume. Use a realistic quantity rather than the number a subscription sends automatically. If you may stop before the next shipment, note the cancellation deadline and any remaining commitment. This calculation is an estimate based on the terms you enter, not a prediction of future prices."),
            ("Check what membership actually unlocks", "List the specific benefits you expect to use, such as shipping, member prices, or access to a service. Compare their value with the membership fee using purchases you already planned. Do not count a benefit you would not use or assume a discount applies to every product. Check exclusions, participating sellers, minimum spends, and whether the price requires an annual commitment."),
            ("Find the cancellation path before enrolling", "Review how to cancel, when cancellation takes effect, and whether it stops only future renewals or also an order already processing. Save the confirmation page or email and set a calendar reminder before a trial ends. Avoid relying on a promise that you can cancel later if the terms do not say how. For app-based subscriptions, verify which account and store controls the billing."),
            ("Compare the non-subscription option too", "A one-time purchase may have a higher sticker price and a lower total if you do not need recurring shipments or membership benefits. Compare equivalent sizes, delivery charges, return rules, and warranty coverage. For perishable or seasonal items, include the risk that the next shipment arrives before you can use the previous one. Buying less can be the better value when it reduces unused inventory."),
            ("Record the terms you relied on", "Keep the offer source, checked date, introductory period, renewal amount, billing frequency, and cancellation deadline together. If the checkout summary differs from the promotion page, use the final order terms shown before payment. Recheck before renewing because pricing and benefit rules can change. Mak3Deals should describe recurring requirements only when they are stated by the source and should not call a first-order price a permanent price."),
        ],
    },
    {
        "slug": "spot-lookalike-product-listings",
        "title": "Spot product listings that look alike but are not the same deal",
        "dek": "A similar photo or headline does not prove that two listings are the same product. Match identifiers, seller, condition, and included parts before comparing.",
        "category": "Product research",
        "sections": [
            ("Match the exact model or product identifier", "Start with the manufacturer, model number, size, color, capacity, and version. For electronics, a single letter or suffix can identify a different generation or configuration. For household goods, compare dimensions, quantity, material, and included accessories. Use the retailer's product details and the manufacturer's information when available; a matching hero image alone is not enough."),
            ("Compare condition and seller", "Check whether the listing is new, open-box, refurbished, renewed, or used. Identify the seller that will fulfill the order, especially on a marketplace where the retailer hosts offers from other businesses. Review seller ratings and return rules using the retailer's own current page. A lower price from a different seller or condition should be shown as a separate option, not described as the same item at a discount."),
            ("Read what is included", "Look for the package contents, warranty, region, compatibility, and any required add-on. A bundle may include accessories that a standalone product does not, while a lower-priced listing may omit them. Check whether software, installation, or consumables are included or sold separately. If the product details do not make the difference clear, do not infer it from the image or title."),
            ("Compare prices on equivalent terms", "Use the same model, condition, seller type, and package contents for each price. Add shipping and mandatory fees, then account for any coupon only if the shopper can meet its requirements. A crossed-out reference price is useful only when its basis and the item match are clear. If the comparison price is unsupported or the listings differ, compare totals without claiming a percent discount."),
            ("Check warranty, returns, and support", "Read who handles a warranty claim and how long the return window lasts. Look for restocking fees, return shipping, final-sale restrictions, and any requirement to use the original packaging. A modest price difference may not outweigh a meaningful change in support or return terms. Keep the retailer's policy page or order summary for reference, and verify details again before buying."),
            ("Use a short pre-checkout checklist", "Before clicking through, confirm model, condition, seller, quantity, included accessories, delivery fee, return policy, and final total. If one element is unknown, mark the comparison as incomplete rather than filling in the gap. This is especially important when a promotion points to a category page rather than a single product. The retailer page at the time of purchase is the final source for current availability and terms."),
        ],
    },
    {
        "slug": "compare-cashback-and-rewards",
        "title": "Compare cashback and rewards without counting uncertain money twice",
        "dek": "A reward can reduce the effective cost only if you qualify and it tracks. Keep the checkout price, reward terms, and payment benefits separate until each is confirmed.",
        "category": "Rewards and offers",
        "sections": [
            ("Start with the amount charged at checkout", "Record the retailer's final order total first. Do not subtract a reward that has not posted or treat a points estimate as cash. Separate any coupon applied by the retailer from a card benefit, loyalty credit, or third-party cashback offer. This makes it easier to see which savings actually changed the amount charged and which still depend on later approval."),
            ("Read eligibility and tracking terms", "Check the eligible products, retailer, account, device, browser settings, and payment method named in the offer. Some rewards exclude gift cards, marketplace sellers, subscriptions, or purchases made after clicking another promotion. Note any required activation and the time limit to complete checkout. If tracking is blocked or the purchase path changes, the reward may not qualify even when the order itself is valid."),
            ("Account for caps, delays, and expiration", "Look for a maximum reward, minimum spend, pending period, expiration date, and redemption threshold. A percentage offer may stop earning after a cap, and points may expire or be usable only in a particular catalog. Treat a pending reward as uncertain until the program confirms it. Do not rely on a delayed credit to cover a bill that is due before the reward becomes available."),
            ("Compare the purchase without the reward", "Ask whether the item is still a good choice at the full checkout price. Compare the same model and condition across eligible sellers, including shipping and return terms. A reward should not turn a higher price or unnecessary purchase into a bargain on paper. If a card benefit changes your payment choice, consider interest or annual fees separately; carrying a balance can outweigh a small reward."),
            ("Avoid double-counting stacked promotions", "Use a simple ledger: retailer markdown, coupon, loyalty benefit, card reward, and third-party cashback each get their own row. Confirm each program allows the other incentives before adding them together. If a discount is removed when another code is applied, use the checkout total rather than adding both headline values. Keep screenshots or confirmation details for offers that require activation."),
            ("Reconcile after the order", "After the return window or tracking period, compare the receipt with the reward account. Record what posted, what remains pending, and what was denied. If a reward is missing, use the program's stated support process and provide its required order details without sharing passwords or full payment numbers. A past successful reward does not guarantee the same terms or tracking result on a later purchase."),
        ],
    },
    {
        "slug": "make-a-seasonal-purchase-plan",
        "title": "Plan a large purchase without letting a countdown choose for you",
        "dek": "A limited-time banner can add pressure. Set your requirements and comparison price before shopping so you can tell a real fit from an urgent headline.",
        "category": "Purchase planning",
        "sections": [
            ("Write down the requirements first", "List the model, size, capacity, compatibility, delivery date, warranty, and return terms that matter. Decide which features are necessary and which are optional. This reduces the temptation to pay for a larger bundle or a more expensive model because a promotion makes it look like a better value. If another household member will use the item, agree on the requirements before comparing listings."),
            ("Set a comparison range using equivalent products", "Gather prices for the same model or for genuinely comparable alternatives, and note the seller and condition for each. A price observed on a different configuration is not a useful baseline. Keep the date and source with each observation. You do not need a perfect long-term price history; even a small set of equivalent, dated observations is better than relying on an unverified crossed-out price."),
            ("Calculate the full cost of ownership", "Add the purchase price, delivery, installation, required accessories, maintenance items, and any recurring service you expect to need. Consider likely energy or consumable use only when you have a source and a reasonable estimate. Keep optional upgrades separate. A lower initial price may lead to a higher total when essential parts or services are excluded."),
            ("Read the offer deadline and purchase conditions", "Check the stated end time, location, membership requirement, coupon action, stock limitation, and eligible configuration. A countdown clock or 'while supplies last' message does not prove that the price is the lowest available or that the product fits. If the terms are not clear, open the retailer's details or contact the retailer before committing."),
            ("Decide what would make you walk away", "Set a maximum total, a minimum warranty or return period, and the latest acceptable delivery date. If the checkout exceeds your limit or changes the seller, stop and compare again. This rule helps separate a deadline from your actual needs. A missed promotion is not a loss if the replacement item costs more than you planned or fails your requirements."),
            ("Save the order facts after purchase", "Keep the final order summary, item identifier, seller, delivery promise, and return deadline. Check the shipment and verify that the delivered model and condition match the listing. If a price adjustment or return is available, follow the retailer's current written policy. These records make future comparisons more accurate without claiming that a past price is available today."),
        ],
    },
]

GUIDE_REVIEWED_ON = "2026-11-28"
for guide in GUIDES:
    guide.setdefault("author", "Mak3Deals Editorial Desk")
    guide.setdefault("reviewed_on", GUIDE_REVIEWED_ON)
    word_count = sum(len(f"{heading} {body}".split()) for heading, body in guide["sections"])
    guide.setdefault("reading_minutes", max(3, (word_count + 179) // 180))

GUIDE_BY_SLUG = {guide["slug"]: guide for guide in GUIDES}
GUIDE_REDIRECTS = {
    "spot-a-real-deal": "compare-the-final-price",
    "electronics-price-check": "compare-the-final-price",
    "home-improvement-deal-check": "compare-the-final-price",
    "shipping-can-change-the-deal": "compare-the-final-price",
    "membership-and-subscription-traps": "how-to-use-coupon-codes",
    "local-deal-submissions": "how-mak3deals-checks-offers",
}
