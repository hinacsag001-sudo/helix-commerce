import numpy as np
import json
import pytest

from conftest import TestingSessionLocal

from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding
)


def test_create_document_saves_embedding(client):
    response = client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    assert response.status_code == 201

    document_id = response.json()["id"]

    db = TestingSessionLocal()

    try:
        embedding_record = db.query(KnowledgeEmbedding).filter(
            KnowledgeEmbedding.document_id == document_id
        ).first()

        assert embedding_record is not None

        vector = json.loads(embedding_record.embedding)

        assert len(vector) == 384
        assert np.linalg.norm(vector) == pytest.approx(1.0, abs=1e-5)

    finally:
        db.close()


def test_update_document_updates_embedding(client):
    response = client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    document_id = response.json()["id"]

    db = TestingSessionLocal()

    try:
        old_embedding = db.query(KnowledgeEmbedding).filter(
            KnowledgeEmbedding.document_id == document_id
        ).first().embedding

    finally:
        db.close()

    update_response = client.put(
        f"/knowledge-base/{document_id}",
        json={
            "title": "Updated Return Policy",
            "content": "Customers can return products within 30 days.",
            "category": "Updated Policy"
        }
    )

    assert update_response.status_code == 200

    db = TestingSessionLocal()

    try:
        updated_embedding = db.query(KnowledgeEmbedding).filter(
            KnowledgeEmbedding.document_id == document_id
        ).first().embedding

        assert updated_embedding != old_embedding

    finally:
        db.close()


def test_delete_document_deletes_embedding(client):
    response = client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    document_id = response.json()["id"]

    delete_response = client.delete(
        f"/knowledge-base/{document_id}"
    )

    assert delete_response.status_code == 200

    db = TestingSessionLocal()

    try:
        embedding_record = db.query(KnowledgeEmbedding).filter(
            KnowledgeEmbedding.document_id == document_id
        ).first()

        document = db.query(KnowledgeBase).filter(
            KnowledgeBase.id == document_id
        ).first()

        assert embedding_record is None
        assert document is None

    finally:
        db.close()
