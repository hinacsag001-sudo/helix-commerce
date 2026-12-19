from conftest import TestingSessionLocal

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)

from helixcommerce.services.embedding_backfill import (
    backfill_missing_embeddings
)
def test_backfill_creates_missing_embeddings(client):

    db = TestingSessionLocal()

    try:
        document = KnowledgeBase(
            title="Return Policy",
            content="Customers can return products within 7 days.",
            category="Policy",
            business_id=1
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        result = backfill_missing_embeddings(db)

        assert result == 1

        embedding = db.query(KnowledgeEmbedding).filter(
            KnowledgeEmbedding.document_id == document.id
        ).first()

        assert embedding is not None

    finally:
        db.close()
def test_backfill_does_not_regenerate_existing_embeddings(client):

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders arrive within 3 to 5 days.",
            "category": "Shipping"
        }
    )

    db = TestingSessionLocal()

    try:
        result = backfill_missing_embeddings(db)

        assert result == 0

    finally:
        db.close()