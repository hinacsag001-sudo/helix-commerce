
from sqlalchemy.orm import Session

from helixcommerce.services.hybrid_retrieval import (
    retrieve_hybrid_knowledge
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

    # Step 3: Retrieve knowledge from intent-based category
    category = INTENT_CATEGORY_MAP.get(intent)

    relevant_documents = retrieve_hybrid_knowledge(
        db=db,
        business_id=business_id,
        query=customer_query,
        limit=5,
        category=category
    )

    # Step 4: Fallback to all categories if no result found
    if not relevant_documents and category:
        relevant_documents = retrieve_hybrid_knowledge(
            db=db,
            business_id=business_id,
            query=customer_query,
            limit=5
        )

    # Step 3: Handle missing information
    if not relevant_documents:
        return {
            "status": "not_found",
            "message": "No relevant information found in the business knowledge base.",
            "intent": intent,
            "answer": (
                "I'm sorry, but I don't have enough information "
                "to answer your question. Please contact our support team."
            ),
            "sources": []
        }

    # Step 4: Prepare answer from retrieved documents
    answer_parts = []

    for document in relevant_documents:
        answer_parts.append(
            f"{document.title}: {document.content}"
        )

    answer = (
        "Here is the relevant information from our knowledge base:\n\n"
        + "\n\n".join(answer_parts)
    )

    # Step 5: Return final response
    return {
        "status": "success",
        "message": "Answer retrieved successfully.",
        "intent": intent,
        "answer": answer,
        "sources": [
            {
                "document_id": document.id,
                "title": document.title
            }
            for document in relevant_documents
        ]
    }
