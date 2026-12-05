"""The topic list ("taxonomy") for B2B kirana-ordering apps: one shared definition used by the AI tagger,
the analysis and the dashboard.

Design (same as the Notion project): aspect-based sentiment analysis. A review is split into separate
POINTS; each point gets a neutral TOPIC (what it is about) and a TYPE (positive / negative / neutral /
request). Then the whole review gets an OVERALL sentiment.

Topics follow a kirana owner's ordering journey (see JOURNEY below): find out if the app serves my shop ->
browse and order -> pay -> receive the goods -> sort out problems afterwards.
"""

TOPICS = {
    "delivery": ("Delivery speed and reliability: late or slow delivery, delivery time promises, delivery slots, "
                 "orders cancelled or not delivered, delivery person behaviour."),
    "order_accuracy": "Wrong, missing, short, damaged, near-expiry or expired items in the delivered order.",
    "availability": ("Product range and stock: items out of stock, brands or SKUs not available, wide or narrow "
                     "selection, 'all products available'."),
    "pricing": ("Prices and margins: rates compared with the distributor or local market, wholesale rates, "
                "margin for the shop, MRP, price increases, 'rate is good'."),
    "offers": "Schemes, discounts, cashback, coupons, free gifts, loyalty rewards.",
    "payments_credit": ("Paying for orders: cash on delivery, online payment failures, credit / udhaar / pay-later "
                        "limits, wallet, money deducted, invoices and GST bills."),
    "returns_refunds": "Returning goods, return pickup, refunds, money not returned.",
    "serviceability": ("Whether the app serves the shop at all: location or pincode not serviceable, area not "
                       "covered, minimum order value, account or shop verification, GST/KYC to register."),
    "app_experience": ("Using the app: ordering flow, search, layout, language, bugs, crashes, login or OTP, "
                       "app updates, slowness of the app itself."),
    "support_sales": ("Help from people at the company, ONLY when the review names them: customer care, helpline, "
                      "calls or emails not answered, complaints not resolved, the sales representative or field team "
                      "visiting the shop. A bare 'good service' / 'bad service' with no detail is 'overall', and "
                      "'fast service' about delivery is 'delivery'."),
    "overall": ("A general verdict on the whole app or company without naming a specific topic: 'best app for my "
                "shop', 'good service', 'very nice service', 'bad service', 'nice platform for B2B', 'worst app', "
                "'fraud company'. Do NOT add an "
                "overall point just for a closing remark when the review already has specific praise or "
                "complaints; that feeling goes into overall_sentiment and churn_signal instead."),
    "other": "Off-topic, spam, a personal message, or too unclear to place.",
}

# Which stage of the kirana owner's ordering journey each topic belongs to (overall/other: none).
JOURNEY = {
    "1. Onboard": ["serviceability"],
    "2. Browse & order": ["availability", "pricing", "offers", "app_experience"],
    "3. Pay": ["payments_credit"],
    "4. Receive": ["delivery", "order_accuracy"],
    "5. After-sales": ["returns_refunds", "support_sales"],
}

POINT_TYPES = {
    "positive": "The user likes this.",
    "negative": "The user dislikes this or has a problem with it.",
    "neutral": "A plain statement or question with no clear feeling.",
    "request": "The user asks for something new or for something to come back.",
}

SEVERITY = {  # only for negative points
    "none": "Not a negative point.",
    "low": "Minor annoyance; the shop still orders happily.",
    "medium": "Real friction that costs the shop time, money or sales.",
    "high": "Blocks ordering entirely, loses the shop money or stock, or drives the shop away.",
}

OVERALL = {
    "positive": "Praise only, or praise with a tiny complaint; usually 4-5 stars.",
    "mixed": "Clear praise AND a clear complaint; often 3 stars.",
    "negative": "Mostly complaints; usually 1-2 stars.",
    "neutral": "A question or plain statement with no feeling.",
}
