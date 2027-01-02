from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member
from helixcommerce.api.schemas import (
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    KnowledgeSearchRequest,
)
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import KnowledgeBase, User
from helixcommerce.services.embedding_storage import (
    delete_document_embedding,
    save_document_embedding,
)
from helixcommerce.services.hybrid_retrieval import retrieve_hybrid_knowledge


router = APIRouter(
    prefix="/knowledge-base",
    tags=["Knowledge Base"],
)


@router.post("/", status_code=201)
def create_knowledge_document(
    document_data: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    new_document = KnowledgeBase(
        title=document_data.title,
        content=document_data.content,
        category=document_data.category,
        business_id=current_user.business_id,
    )

    try:
        db.add(new_document)
        db.flush()
        save_document_embedding(db, new_document)
        db.commit()
        db.refresh(new_document)
        return new_document
    except Exception:
        db.rollback()
        raise


@router.get("/")
def get_knowledge_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    return (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.business_id == current_user.business_id)
        .order_by(KnowledgeBase.id.desc())
        .all()
    )


@router.post("/search")
def search_knowledge_documents(
    search_data: KnowledgeSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    return retrieve_hybrid_knowledge(
        db=db,
        business_id=current_user.business_id,
        query=search_data.query,
        limit=search_data.limit,
    )


@router.get("/{document_id}")
def get_knowledge_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    document = (
        db.query(KnowledgeBase)
        .filter(
            KnowledgeBase.id == document_id,
            KnowledgeBase.business_id == current_user.business_id,
        )
        .first()
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Knowledge document not found!")
    return document


@router.put("/{document_id}")
def update_knowledge_document(
    document_id: int,
    document_data: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    document = (
        db.query(KnowledgeBase)
        .filter(
            KnowledgeBase.id == document_id,
            KnowledgeBase.business_id == current_user.business_id,
        )
        .first()
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Knowledge document not found!")

    try:
        document.title = document_data.title
        document.content = document_data.content
        document.category = document_data.category
        save_document_embedding(db, document)
        db.commit()
        db.refresh(document)
        return {
            "message": "Knowledge document updated successfully!",
            "document": document,
        }
    except Exception:
        db.rollback()
        raise


@router.delete("/{document_id}")
def delete_knowledge_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    document = (
        db.query(KnowledgeBase)
        .filter(
            KnowledgeBase.id == document_id,
            KnowledgeBase.business_id == current_user.business_id,
        )
        .first()
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Knowledge document not found!")

    try:
        delete_document_embedding(db, document_id)
        db.delete(document)
        db.commit()
        return {
            "message": "Knowledge document deleted successfully!",
            "deleted_document_id": document_id,
        }
    except Exception:
        db.rollback()
        raise
