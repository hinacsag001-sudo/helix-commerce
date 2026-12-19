INTENT_CATEGORIES = [
    "order_tracking",
    "return",
    "refund",
    "shipping",
    "product_inquiry",
    "payment",
    "general_inquiry",
    "unknown"
]
INTENT_KEYWORDS = {
    "order_tracking": [
        "where is my order",
        "track my order",
        "order status",
        "order location",
        "when will my order arrive"
    ],

    "return": [
        "return",
        "send back",
        "return policy",
        "exchange"
    ],

    "refund": [
        "refund",
        "money back",
        "get my money back",
        "reimbursement"
    ],

    "shipping": [
        "shipping",
        "delivery charges",
        "delivery time",
        "shipping cost",
        "deliver"
    ],

    "product_inquiry": [
        "product",
        "price",
        "availability",
        "available",
        "stock",
        "details"
    ],

    "payment": [
        "payment",
        "pay",
        "paid",
        "payment method",
        "transaction"
    ],

    "general_inquiry": [
        "help",
        "support",
        "information",
        "question"
    ]
}
def classify_intent(customer_query: str) -> str:

    if not customer_query or not customer_query.strip():
        return "unknown"

    query = customer_query.lower().strip()

    for intent, keywords in INTENT_KEYWORDS.items():

        for keyword in keywords:

            if keyword in query:
                return intent

    return "unknown"
INTENT_CATEGORY_MAP = {
    "order_tracking": "order_tracking",
    "return": "return",
    "refund": "refund",
    "shipping": "shipping",
    "product_inquiry": "product",
    "payment": "payment",
    "general_inquiry": "general",
    "unknown": None
}