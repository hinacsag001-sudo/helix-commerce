import re

INTENT_CATEGORIES = [
    "order_tracking",
    "return",
    "refund",
    "shipping",
    "product_inquiry",
    "payment",
    "general_inquiry",
    "unknown",
]

INTENT_KEYWORDS = {
    "order_tracking": [
        "where is my order",
        "track my order",
        "track order",
        "check my order",
        "check order",
        "order status",
        "order location",
        "order number",
        "order #",
        "my order",
        "when will my order arrive",
        "status of order",
    ],
    "return": [
        "return",
        "send back",
        "return policy",
        "exchange",
    ],
    "refund": [
        "refund",
        "money back",
        "get my money back",
        "reimbursement",
    ],
    "shipping": [
        "shipping",
        "delivery charges",
        "delivery time",
        "shipping cost",
        "deliver",
    ],
    "product_inquiry": [
        "product",
        "price",
        "cost of",
        "availability",
        "available",
        "in stock",
        "stock",
        "details",
        "show me",
        "looking for",
        "do you have",
        "do you sell",
        "recommend",
        "buy",
        "purchase",
        "catalog",
        "collection",
        "items",
        "what else",
    ],
    "payment": [
        "payment",
        "pay",
        "paid",
        "payment method",
        "transaction",
    ],
    "general_inquiry": [
        "help",
        "support",
        "information",
        "question",
    ],
}

INTENT_CATEGORY_MAP = {
    "order_tracking": "order_tracking",
    "return": "return",
    "refund": "refund",
    "shipping": "shipping",
    "product_inquiry": "product",
    "payment": "payment",
    "general_inquiry": "general",
    "unknown": None,
}

ORDER_REF_PATTERN = re.compile(r"\bORD-\d+\b", re.IGNORECASE)


def classify_intent(customer_query: str) -> str:
    if not customer_query or not customer_query.strip():
        return "unknown"

    query = customer_query.lower().strip()

    # Any explicit order reference (e.g., ORD-1001) is always order tracking.
    if ORDER_REF_PATTERN.search(query):
        return "order_tracking"

    for intent, keywords in INTENT_KEYWORDS.items():
        for keyword in keywords:
            if keyword in query:
                return intent

    return "unknown"
