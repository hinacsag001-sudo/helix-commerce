
import json
import numpy as np

from sqlalchemy.orm import Session

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)

from helixcommerce.services.embedding_service import (
    generate_embedding
)


def retrieve_semantic_knowledge_with_scores(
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

    # Step 3: Build database query
    documents_query = (
        db.query(KnowledgeBase, KnowledgeEmbedding)
        .join(
            KnowledgeEmbedding,
            KnowledgeBase.id == KnowledgeEmbedding.document_id
        )
        .filter(
            KnowledgeBase.business_id == business_id
        )
    )

    # Step 4: Apply optional category filter
    if category:
        documents_query = documents_query.filter(
            KnowledgeBase.category == category
        )

    documents = documents_query.all()

    if not documents:
        return []

    # Step 5: Generate query embedding
    query_embedding = generate_embedding(query)

    # Step 6: Calculate cosine similarity
    scored_documents = []

    for document, stored_embedding in documents:
        document_embedding = np.array(
            json.loads(stored_embedding.embedding)
        )

        similarity = float(
            np.dot(query_embedding, document_embedding)
        )

        scored_documents.append(
            (document, similarity)
        )

    # Step 7: Rank documents by similarity
    scored_documents.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return scored_documents[:limit]


def retrieve_semantic_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    # Preserve existing document-only return format
    scored_results = retrieve_semantic_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category
    )

    return [
        document
        for document, score in scored_results
    ]
