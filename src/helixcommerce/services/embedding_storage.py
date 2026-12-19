
import json

from sqlalchemy.orm import Session

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)
from helixcommerce.services.embedding_service import generate_embedding


def save_document_embedding(
    db: Session,
    document: KnowledgeBase
):
    document_text = (
        f"{document.title}. "
        f"{document.category}. "
        f"{document.content}"
    )

    embedding_vector = generate_embedding(document_text)

    embedding_json = json.dumps(
        embedding_vector.tolist()
    )

    existing_embedding = db.query(KnowledgeEmbedding).filter(
        KnowledgeEmbedding.document_id == document.id
    ).first()

    if existing_embedding:
        existing_embedding.embedding = embedding_json

    else:
        new_embedding = KnowledgeEmbedding(
            document_id=document.id,
            embedding=embedding_json
        )

        db.add(new_embedding)


def delete_document_embedding(
    db: Session,
    document_id: int
):
    embedding = db.query(KnowledgeEmbedding).filter(
        KnowledgeEmbedding.document_id == document_id
    ).first()

    if embedding:
        db.delete(embedding)
