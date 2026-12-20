
from sqlalchemy.orm import Session

from helixcommerce.services.hybrid_retrieval import (
    retrieve_hybrid_knowledge_with_scores
)

from helixcommerce.services.confidence_handler import (
    evaluate_confidence
)
from helixcommerce.agents.intent_classifier import (
    classify_intent,
    INTENT_CATEGORY_MAP
)


def customer_support_agent(
    db: Session,
    business_id: int,
    customer_query: str
):
    # Step 1: Validate customer query
    if not customer_query or not customer_query.strip():
        return {
            "status": "error",
            "message": "Customer query cannot be empty.",
            "answer": None,
            "sources": []
        }

    # Step 2: Classify customer intent
    intent = classify_intent(customer_query)

    category = INTENT_CATEGORY_MAP.get(intent)

    # Step 3: Retrieve scored knowledge
    relevant_results = retrieve_hybrid_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=customer_query,
        limit=5,
        category=category
    )

    # Step 4: Fallback to all categories
    if not relevant_results and category:
        relevant_results = retrieve_hybrid_knowledge_with_scores(
            db=db,
            business_id=business_id,
            query=customer_query,
            limit=5
        )

    # Step 5: Handle missing knowledge
    if not relevant_results:
        return {
            "status": "not_found",
            "message": "No relevant information found.",
            "intent": intent,
            "confidence": "none",
            "answer": (
                "I'm sorry, but I don't have enough information "
                "to answer your question. Please contact our support team."
            ),
            "sources": []
        }

    # Step 6: Evaluate the top retrieval result
    best_result = relevant_results[0]

    confidence_result = evaluate_confidence(
        rrf_score=best_result["rrf_score"],
        semantic_similarity=best_result["semantic_similarity"]
    )

    confidence_level = confidence_result["level"]

    # Step 7: Prepare source information
    sources = [
        {
            "document_id": item["document"].id,
            "title": item["document"].title
        }
        for item in relevant_results
    ]

    # Step 8: Handle low confidence
    if confidence_level == "low":
        return {
            "status": "needs_clarification",
            "message": "More information is needed.",
            "intent": intent,
            "confidence": confidence_level,
            "answer": (
                "Could you please provide more details about "
                "your question so I can assist you accurately?"
            ),
            "sources": sources
        }

    # Step 9: Handle no confidence
    if confidence_level == "none":
        return {
            "status": "not_found",
            "message": "Retrieved information is not sufficiently relevant.",
            "intent": intent,
            "confidence": confidence_level,
            "answer": (
                "I'm sorry, but I cannot confidently answer "
                "your question. Please contact our support team."
            ),
            "sources": []
        }

    # Step 10: Prepare high-confidence answer
    answer_parts = []

    for item in relevant_results:
        document = item["document"]

        answer_parts.append(
            f"{document.title}: {document.content}"
        )

    answer = (
        "Here is the relevant information from our knowledge base:\n\n"
        + "\n\n".join(answer_parts)
    )

    return {
        "status": "success",
        "message": "Answer retrieved successfully.",
        "intent": intent,
        "confidence": confidence_level,
        "answer": answer,
        "sources": sources
    }
