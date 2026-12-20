
import re

from sqlalchemy.orm import Session

from helixcommerce.database.models import KnowledgeBase


STOP_WORDS = {
    "the", "is", "are", "am", "a", "an",
    "can", "i", "you", "we", "do", "does",
    "what", "when", "where", "how", "my",
    "your", "to", "of", "in", "on", "for",
    "and", "or", "it", "this", "that", "but"
}


SYNONYMS = {
    "money": ["refund"],
    "back": ["refund"],
    "parcel": ["order", "shipment"],
    "arrive": ["delivery"],
    "failed": ["unsuccessful"]
}


def retrieve_knowledge(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str = None
):
    # Step 1: Validate query and limit
    if not query or not query.strip():
        return []

    if limit <= 0:
        return []

    # Step 2: Extract keywords
    keywords = set(
        re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
    )

    keywords -= STOP_WORDS

    if not keywords:
        return []

    # Step 3: Expand keywords using synonyms
    expanded_keywords = set(keywords)

    for keyword in keywords:
        expanded_keywords.update(
            SYNONYMS.get(keyword, [])
        )

    # Step 4: Fetch business-specific documents
    documents_query = db.query(KnowledgeBase).filter(
        KnowledgeBase.business_id == business_id
    )

    if category:
        documents_query = documents_query.filter(
            KnowledgeBase.category == category
        )

    documents = documents_query.all()

    # Step 5: Calculate keyword scores
    scored_documents = []

    for document in documents:
        searchable_text = (
            f"{document.title} "
            f"{document.content} "
            f"{document.category}"
        ).lower()

        score = sum(
            1 for keyword in expanded_keywords
            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                searchable_text
            )
        )

        if score > 0:
            scored_documents.append((score, document))

    # Step 6: Rank documents
    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True
    )

    # Step 7: Return top results
    return [
        document
        for score, document in scored_documents[:limit]
    ]
