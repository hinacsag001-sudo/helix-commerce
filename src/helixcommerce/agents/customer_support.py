import re
from sqlalchemy.orm import Session

from helixcommerce.agents.intent_classifier import (
    INTENT_CATEGORY_MAP,
    classify_intent,
)
from helixcommerce.agents.tools import (
    OrderLookupInput,
    get_business_profile,
    get_order_status,
)
from helixcommerce.services.confidence_handler import evaluate_confidence
from helixcommerce.services.hybrid_retrieval import retrieve_hybrid_knowledge_with_scores
from helixcommerce.services.llm_service import synthesize_grounded_answer


def _extract_order_number(customer_query: str) -> str | None:
    match = re.search(r"\b(ORD-\d+|\d{3,})\b", customer_query, re.IGNORECASE)
    return match.group(1) if match else None


def _extract_customer_name(customer_query: str) -> str | None:
    """
    Extract optional customer name from natural phrases like:
    - "Track order ORD-1001 for Ayesha Khan"
    - "Order ORD-1001, name: Ayesha Khan"
    - "My name is Ayesha Khan"
    """
    patterns = [
        r"(?:customer\s+)?name\s*(?:is|:)\s*([A-Za-z][A-Za-z\s.'-]{1,60})",
        r"\bmy\s+name\s+is\s+([A-Za-z][A-Za-z\s.'-]{1,60})",
        r"\bi\s+am\s+([A-Za-z][A-Za-z\s.'-]{1,60})",
        r"\bfor\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,3})\s*[?.!]*$",
    ]
    for pattern in patterns:
        match = re.search(pattern, customer_query.strip(), re.IGNORECASE)
        if match:
            candidate = match.group(1).strip(" .,!?")
            if len(candidate) >= 2:
                return candidate
    return None


def lookup_customer_order(
    db: Session,
    business_id: int,
    customer_query: str,
    customer_name: str | None = None,
):
    business_context = get_business_profile(db, business_id)
    store_name = business_context.name if business_context else "our store"

    order_number = _extract_order_number(customer_query)
    verified_name = (customer_name or "").strip() or _extract_customer_name(customer_query)

    if not order_number:
        return {
            "status": "needs_clarification",
            "requires_verification": True,
            "missing": ["order_number", "customer_name"] if not verified_name else ["order_number"],
            "business_name": store_name,
            "message": "Order number is required.",
            "answer": (
                f"To check an order at {store_name}, please share your order number "
                "(e.g., ORD-1001) and the full name used on the order."
            ),
        }

    if not verified_name:
        return {
            "status": "needs_clarification",
            "requires_verification": True,
            "missing": ["customer_name"],
            "order_number_hint": order_number,
            "business_name": store_name,
            "message": "Customer name is required to verify order ownership.",
            "answer": (
                f"For privacy, please provide the full name on order {order_number.upper()} "
                f"so I can verify and share its status with you."
            ),
        }

    order = get_order_status(
        db,
        OrderLookupInput(
            business_id=business_id,
            order_number=order_number,
            customer_name=verified_name,
        ),
    )

    if order is None:
        return {
            "status": "not_found",
            "business_name": store_name,
            "message": "Order not found or name did not match.",
            "answer": (
                f"I could not find an order matching {order_number.upper()} under the name "
                f"\"{verified_name}\" at {store_name}. Please double-check both details."
            ),
        }

    currency = business_context.currency if business_context else "PKR"
    fallback = (
        f"Hi {order.customer_name}! Your {store_name} order {order.order_number} "
        f"(total {currency} {order.total_amount:,.0f}) is currently {order.status}."
    )
    order_payload = {
        "order_number": order.order_number,
        "status": order.status,
        "total_amount": order.total_amount,
    }
    if business_context:
        answer, mode = synthesize_grounded_answer(
            business_context=business_context.model_dump(),
            role_name="Customer Support",
            customer_query=customer_query,
            verified_data={"order": order_payload, "customer_name": order.customer_name},
            fallback_answer=fallback,
        )
    else:
        answer, mode = fallback, "deterministic"

    return {
        "status": "success",
        "business_name": store_name,
        "generation_mode": mode,
        "message": "Order status retrieved successfully.",
        "order": order_payload,
        "answer": answer,
    }


def customer_support_agent(
    db: Session,
    business_id: int,
    customer_query: str,
    customer_name: str | None = None,
):
    if not customer_query or not customer_query.strip():
        return {
            "status": "error",
            "message": "Customer query cannot be empty.",
            "answer": None,
            "sources": [],
        }

    business_context = get_business_profile(db, business_id) if db is not None else None
    store_name = business_context.name if business_context else "our store"
    intent = classify_intent(customer_query)

    if intent == "order_tracking":
        return lookup_customer_order(
            db=db,
            business_id=business_id,
            customer_query=customer_query,
            customer_name=customer_name,
        )

    category = INTENT_CATEGORY_MAP.get(intent)

    relevant_results = retrieve_hybrid_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=customer_query,
        limit=5,
        category=category,
    )

    if not relevant_results and category:
        relevant_results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=business_id,
            query=customer_query,
            limit=5,
        )

    if not relevant_results:
        return {
            "status": "not_found",
            "message": "No relevant information found.",
            "business_name": store_name,
            "intent": intent,
            "confidence": "none",
            "answer": (
                f"I'm sorry, I don't have that information in {store_name}'s knowledge base yet. "
                "Please contact our support team directly."
            ),
            "sources": [],
        }

    best_result = relevant_results[0]
    best_sim = best_result.get("semantic_similarity")
    confidence_result = evaluate_confidence(
        rrf_score=best_result["rrf_score"],
        semantic_similarity=best_sim,
    )
    confidence_level = confidence_result["level"]

    # Keep only genuinely relevant documents (drop low-similarity filler results).
    filtered_results = [best_result]
    for item in relevant_results[1:]:
        sim = item.get("semantic_similarity")
        rrf = item.get("rrf_score", 0.0)
        if sim is not None and best_sim is not None:
            if sim >= 0.45 and (best_sim - sim) <= 0.15 and rrf >= 0.025:
                filtered_results.append(item)
        elif rrf >= 0.025:
            filtered_results.append(item)

    sources = [
        {
            "document_id": item["document"].id,
            "title": item["document"].title,
        }
        for item in filtered_results
    ]

    if confidence_level == "low":
        return {
            "status": "needs_clarification",
            "message": "More information is needed.",
            "business_name": store_name,
            "intent": intent,
            "confidence": confidence_level,
            "answer": (
                f"Could you please share a bit more detail so I can give you an exact answer from {store_name}'s policies?"
            ),
            "sources": sources,
        }

    if confidence_level == "none":
        return {
            "status": "not_found",
            "message": "Retrieved information is not sufficiently relevant.",
            "business_name": store_name,
            "intent": intent,
            "confidence": confidence_level,
            "answer": (
                f"I'm sorry, but I cannot confidently answer that from {store_name}'s knowledge base. "
                "Please contact our support team."
            ),
            "sources": [],
        }

    answer_parts = [
        f"{item['document'].title}: {item['document'].content}"
        for item in filtered_results
    ]
    fallback = (
        f"Here is the relevant information from {store_name}:\n\n"
        + "\n\n".join(answer_parts)
    )
    kb_payload = [
        {
            "title": item["document"].title,
            "category": getattr(item["document"], "category", None),
            "content": item["document"].content,
        }
        for item in filtered_results
    ]

    if business_context:
        answer, mode = synthesize_grounded_answer(
            business_context=business_context.model_dump(),
            role_name="Customer Support",
            customer_query=customer_query,
            verified_data={"knowledge_articles": kb_payload},
            fallback_answer=fallback,
        )
    else:
        answer, mode = fallback, "deterministic"

    return {
        "status": "success",
        "message": "Answer retrieved successfully.",
        "business_name": store_name,
        "generation_mode": mode,
        "intent": intent,
        "confidence": confidence_level,
        "answer": answer,
        "sources": sources,
    }
