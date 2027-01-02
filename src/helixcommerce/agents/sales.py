from sqlalchemy.orm import Session

from helixcommerce.agents.tools import (
    ProductSearchInput,
    get_business_profile,
    search_products,
)
from helixcommerce.services.llm_service import synthesize_grounded_answer


def sales_agent(db: Session, business_id: int, customer_query: str):
    """
    Business-grounded sales assistant.
    Layer 1: controlled DB product search + store context formatting (always works offline).
    Layer 2: optional LLM synthesis strictly grounded in verified business data.
    """
    if not customer_query or not customer_query.strip():
        return {
            "status": "error",
            "message": "Customer query cannot be empty.",
            "answer": "Please tell me what product you are looking for.",
            "products": [],
        }

    business_context = get_business_profile(db, business_id)
    store_name = business_context.name if business_context else "our store"
    currency = business_context.currency if business_context else "PKR"

    matches = search_products(
        db,
        ProductSearchInput(
            business_id=business_id,
            query=customer_query,
            limit=5,
        ),
    )

    if not matches:
        fallback = (
            f"At {store_name}, I couldn't find an in-stock product matching "
            f"\"{customer_query.strip()}\". Try another keyword or ask about our available items."
        )
        if business_context:
            answer, mode = synthesize_grounded_answer(
                business_context=business_context.model_dump(),
                role_name="Sales",
                customer_query=customer_query,
                verified_data={"matching_products": []},
                fallback_answer=fallback,
            )
        else:
            answer, mode = fallback, "deterministic"

        return {
            "status": "not_found",
            "message": "No matching products were found.",
            "business_name": store_name,
            "generation_mode": mode,
            "answer": answer,
            "products": [],
        }

    products_payload = [item.model_dump() for item in matches]
    bullet_lines = [
        f"• {p['name']} — {currency} {p['price']:,.0f} ({p['stock_quantity']} in stock)"
        + (f": {p['description']}" if p.get("description") else "")
        for p in products_payload
    ]
    fallback = (
        f"Here are matching in-stock items from {store_name}:\n\n"
        + "\n".join(bullet_lines)
    )

    if business_context:
        answer, mode = synthesize_grounded_answer(
            business_context=business_context.model_dump(),
            role_name="Sales",
            customer_query=customer_query,
            verified_data={"matching_products": products_payload},
            fallback_answer=fallback,
        )
    else:
        answer, mode = fallback, "deterministic"

    return {
        "status": "success",
        "message": f"Here are some products matching your query from {store_name}.",
        "business_name": store_name,
        "generation_mode": mode,
        "answer": answer,
        "products": products_payload,
    }
