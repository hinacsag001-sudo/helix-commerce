
import json
import numpy as np
from sqlalchemy.orm import Session

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)
from helixcommerce.services.embedding_service import generate_embedding

def retrieve_semantic_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5
):
    if not query or not query.strip():
        return []

    if limit <= 0:
        return []

    documents = (
        db.query(KnowledgeBase, KnowledgeEmbedding)
        .join(
            KnowledgeEmbedding,
            KnowledgeBase.id == KnowledgeEmbedding.document_id
        )
        .filter(
            KnowledgeBase.business_id == business_id
        )
        .all()
    )

    if not documents:
        return []

    query_embedding = generate_embedding(query)

    scored_documents = []

    for document, stored_embedding in documents:
        document_embedding = np.array(
            json.loads(stored_embedding.embedding)
        )

        similarity = float(
            np.dot(query_embedding, document_embedding)
        )

        scored_documents.append((document, similarity))

    scored_documents.sort(
        key=lambda item: item[1],
        reverse=True
    )

    return [
        document
        for document, score in scored_documents[:limit]
    ]
