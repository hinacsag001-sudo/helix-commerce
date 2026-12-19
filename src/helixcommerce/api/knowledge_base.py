from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import (
    KnowledgeBase,
    KnowledgeEmbedding,
    User
)
from helixcommerce.api.auth import get_current_user
from helixcommerce.api.schemas import (
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    KnowledgeSearchRequest
)
from helixcommerce.services.embedding_storage import (
    save_document_embedding,
    delete_document_embedding
)

router = APIRouter(
    prefix="/knowledge-base",
    tags=["Knowledge Base"]
)
from helixcommerce.services.hybrid_retrieval import (
    retrieve_hybrid_knowledge
)

@router.post("/", status_code=201)
def create_knowledge_document(
    document_data: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_document = KnowledgeBase(
        title=document_data.title,
        content=document_data.content,
        category=document_data.category,
        business_id=current_user.business_id
    )

    try:
        db.add(new_document)

        # Generate document ID without committing.
        db.flush()

        # Generate and store its embedding.
        save_document_embedding(db, new_document)

        # Save document and embedding together.
        db.commit()

        db.refresh(new_document)

        return new_document

    except Exception:
        db.rollback()
        raise

@router.get("/")
def get_knowledge_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    documents = db.query(KnowledgeBase).filter(
        KnowledgeBase.business_id == current_user.business_id
    ).all()

    return documents
@router.post("/search")
def search_knowledge_documents(
    search_data: KnowledgeSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    results = retrieve_hybrid_knowledge(
        db=db,
        business_id=current_user.business_id,
        query=search_data.query,
        limit=search_data.limit
    )

    return results
@router.get("/{document_id}")
def get_knowledge_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(KnowledgeBase).filter(
        KnowledgeBase.id == document_id,
        KnowledgeBase.business_id == current_user.business_id
    ).first()

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge document not found!"
        )

    return document

@router.put("/{document_id}")
def update_knowledge_document(
    document_id: int,
    document_data: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(KnowledgeBase).filter(
        KnowledgeBase.id == document_id,
        KnowledgeBase.business_id == current_user.business_id
    ).first()

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge document not found!"
        )

    try:
        document.title = document_data.title
        document.content = document_data.content
        document.category = document_data.category

        save_document_embedding(db, document)

        db.commit()
        db.refresh(document)

        return {
            "message": "Knowledge document updated successfully!",
            "document": document
        }

    except Exception:
        db.rollback()
        raise

@router.delete("/{document_id}")
def delete_knowledge_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    document = db.query(KnowledgeBase).filter(
        KnowledgeBase.id == document_id,
        KnowledgeBase.business_id == current_user.business_id
    ).first()

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge document not found!"
        )

    try:
        delete_document_embedding(db, document_id)

        db.delete(document)
        db.commit()

        return {
            "message": "Knowledge document deleted successfully!",
            "deleted_document_id": document_id
        }

    except Exception:
        db.rollback()
        raise
