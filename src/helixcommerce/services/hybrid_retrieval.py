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
    limit: int = 5
):
    if not query or not query.strip():
        return []

    if limit <= 0:
        return []

    keyword_results = retrieve_knowledge(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit
    )

    semantic_results = retrieve_semantic_knowledge(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit
    )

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

    ranked_documents = sorted(
        scores,
        key=lambda document_id: scores[document_id],
        reverse=True
    )

    return [
        documents[document_id]
        for document_id in ranked_documents[:limit]
    ]