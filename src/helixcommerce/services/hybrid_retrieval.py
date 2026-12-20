
from sqlalchemy.orm import Session

from helixcommerce.services.knowledge_retrieval import (
    retrieve_knowledge
)

from helixcommerce.services.semantic_retrieval import (
    retrieve_semantic_knowledge_with_scores
)


def retrieve_hybrid_knowledge_with_scores(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    # Step 1: Validate query and limit
    if not query or not query.strip() or limit <= 0:
        return []

    # Step 2: Keyword retrieval
    keyword_results = retrieve_knowledge(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    # Step 3: Semantic retrieval with similarity scores
    semantic_results = retrieve_semantic_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    # Step 4: Prepare score storage
    scores = {}
    documents = {}
    semantic_similarities = {}

    # Step 5: Add keyword ranking scores
    for rank, document in enumerate(keyword_results, start=1):
        scores[document.id] = (
            scores.get(document.id, 0.0)
            + 1 / (60 + rank)
        )

        documents[document.id] = document

    # Step 6: Add semantic ranking scores
    for rank, (document, similarity) in enumerate(
        semantic_results,
        start=1
    ):
        scores[document.id] = (
            scores.get(document.id, 0.0)
            + 1 / (60 + rank)
        )

        documents[document.id] = document
        semantic_similarities[document.id] = similarity

    ranked_ids = sorted(
        scores,
        key=lambda document_id: (
            scores[document_id],
            semantic_similarities.get(document_id, -1.0)
        ),
        reverse=True
    )

    # Step 8: Return documents with evidence
    return [
        {
            "document": documents[document_id],
            "rrf_score": scores[document_id],
            "semantic_similarity": semantic_similarities.get(
                document_id
            )
        }
        for document_id in ranked_ids[:limit]
    ]


def retrieve_hybrid_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    # Preserve the old document-only return format
    scored_results = retrieve_hybrid_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    return [
        item["document"]
        for item in scored_results
    ]
