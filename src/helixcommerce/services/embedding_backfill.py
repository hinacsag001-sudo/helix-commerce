from sqlalchemy.orm import Session

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)

from helixcommerce.services.embedding_storage import (
    save_document_embedding
)
def backfill_missing_embeddings(db: Session):

    documents = (
        db.query(KnowledgeBase)
        .outerjoin(
            KnowledgeEmbedding,
            KnowledgeBase.id == KnowledgeEmbedding.document_id
        )
        .filter(
            KnowledgeEmbedding.id == None
        )
        .all()
    )

    backfilled_count = 0

    try:
        for document in documents:
            save_document_embedding(db, document)
            backfilled_count += 1

        db.commit()

        return backfilled_count

    except Exception:
        db.rollback()
        raise