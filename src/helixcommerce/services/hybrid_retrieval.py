
from sqlalchemy.orm import Session

from helixcommerce.services.knowledge_retrieval import (
    retrieve_knowledge
)

from helixcommerce.services.semantic_retrieval import (
    retrieve_semantic_knowledge
)


def retrieve_hybrid_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    # Step 1: Validate query
    if not query or not query.strip():
        return []

    # Step 2: Validate limit
    if limit <= 0:
        return []

    # Step 3: Keyword retrieval
    keyword_results = retrieve_knowledge(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    # Step 4: Semantic retrieval
    semantic_results = retrieve_semantic_knowledge(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    # Step 5: Combine ranking scores
    scores = {}
    documents = {}

    for rank, document in enumerate(keyword_results, start=1):
        scores[document.id] = scores.get(document.id, 0) + (
            1 / (60 + rank)
        )
        documents[document.id] = document

    for rank, document in enumerate(semantic_results, start=1):
        scores[document.id] = scores.get(document.id, 0) + (
            1 / (60 + rank)
        )
        documents[document.id] = document

    # Step 6: Rank combined results
    ranked_documents = sorted(
        scores,
        key=lambda document_id: scores[document_id],
        reverse=True
    )

    # Step 7: Return top results
    return [
        documents[document_id]
        for document_id in ranked_documents[:limit]
    ]
