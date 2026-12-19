import re

from sqlalchemy.orm import Session

from helixcommerce.database.models import KnowledgeBase


STOP_WORDS = {
    "the", "is", "are", "am", "a", "an",
    "can", "i", "you", "we", "do", "does",
    "what", "when", "where", "how", "my",
    "your", "to", "of", "in", "on", "for",
    "and", "or", "it", "this", "that"
}
def retrieve_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    if not query or not query.strip():
        return []

    if limit <= 0:
        return []
    keywords = set(
        re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
    )

    keywords -= STOP_WORDS

    if not keywords:
        return []

    documents_query = db.query(KnowledgeBase).filter(
        KnowledgeBase.business_id == business_id
    )

    if category:
        documents_query = documents_query.filter(
            KnowledgeBase.category == category
        )

    documents = documents_query.all()

    scored_documents = []

    for document in documents:
        searchable_text = (
            f"{document.title} "
            f"{document.content} "
            f"{document.category}"
        ).lower()

        score = sum(
            1 for keyword in keywords
            if keyword in searchable_text
        )

        if score > 0:
            scored_documents.append((score, document))

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        document
        for score, document in scored_documents[:limit]
    ]