from helixcommerce.agents.intent_classifier import (
    classify_intent
)
def test_classify_order_tracking():
    result = classify_intent("Where is my order?")

    assert result == "order_tracking"
def test_classify_refund():
    result = classify_intent("I want my money back")

    assert result == "refund"
def test_classify_shipping():
    result = classify_intent("What are your delivery charges?")

    assert result == "shipping"
def test_classify_unknown_intent():
    result = classify_intent("Hello, how are you?")

    assert result == "unknown"
def test_classify_product_inquiry():
    result = classify_intent("Is this product available?")

    assert result == "product_inquiry"
def test_classify_payment():
    result = classify_intent("What payment methods do you accept?")

    assert result == "payment"
def test_classify_return():
    result = classify_intent("I want to return this item")

    assert result == "return"
def test_classify_general_inquiry():
    result = classify_intent("I need some help")

    assert result == "general_inquiry"
def test_classify_empty_query():
    result = classify_intent("")

    assert result == "unknown"