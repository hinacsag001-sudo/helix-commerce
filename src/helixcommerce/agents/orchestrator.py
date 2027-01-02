import inspect
import re

from helixcommerce.agents.intent_classifier import classify_intent
from helixcommerce.database.models import AgentConfiguration, Product


_CATALOG_STOP_WORDS = {
    "the", "and", "for", "with", "what", "are", "you", "your", "have", "any",
    "show", "give", "tell", "about", "this", "that", "store", "shop", "hours",
    "open", "time", "policy", "contact", "email", "phone", "address", "hello",
    "hey", "from", "can", "please", "want", "need", "does", "there", "where",
    "when", "how", "who", "why",
}


def _matches_business_product(db, business_id: int, customer_query: str) -> bool:
    """
    Ground unknown queries in the business's own catalog so queries like
    'vitamin c serum' or 'leather tote' route to the sales agent (even if
    the sales agent is currently disabled).
    """
    tokens = {
        w
        for w in re.findall(r"\b[a-z0-9]+\b", customer_query.lower())
        if len(w) > 2 and w not in _CATALOG_STOP_WORDS
    }
    if not tokens:
        return False

    try:
        products = (
            db.query(Product.name, Product.category)
            .filter(Product.business_id == business_id)
            .all()
        )
    except Exception:
        return False

    for name, category in products:
        product_words = set(
            re.findall(r"\b[a-z0-9]+\b", f"{name or ''} {category or ''}".lower())
        )
        if tokens & product_words:
            return True
    return False


class AgentOrchestrator:
    def __init__(self, registry):
        self.registry = registry
        self.intent_agent_map = {
            "order_tracking": "support",
            "return": "support",
            "refund": "support",
            "shipping": "support",
            "payment": "support",
            "general_inquiry": "support",
            "product_inquiry": "sales",
            "unknown": "support",
        }

    def handle_request(
        self,
        db,
        business_id: int,
        customer_query: str,
        customer_name: str | None = None,
    ):
        if not customer_query or not customer_query.strip():
            return {
                "status": "error",
                "message": "Customer query cannot be empty.",
            }

        intent = classify_intent(customer_query)

        # Business-grounded intent fallback: check if query names one of this store's products.
        if intent == "unknown" and db is not None and business_id is not None:
            if _matches_business_product(db, business_id, customer_query):
                intent = "product_inquiry"

        agent_name = self.intent_agent_map.get(intent)

        if agent_name is None:
            return {
                "status": "unavailable",
                "intent": intent,
                "message": "No agent is configured for this request.",
            }

        agent = self.registry.get_agent(agent_name)
        if agent is None:
            return {
                "status": "unavailable",
                "intent": intent,
                "agent": agent_name,
                "message": f"The {agent_name} agent is currently unavailable.",
            }

        if db is not None and business_id is not None:
            configuration = (
                db.query(AgentConfiguration)
                .filter(
                    AgentConfiguration.business_id == business_id,
                    AgentConfiguration.agent_name == agent_name,
                )
                .first()
            )
            if configuration is not None and not configuration.enabled:
                return {
                    "status": "unavailable",
                    "intent": intent,
                    "agent": agent_name,
                    "message": f"The {agent_name} agent is disabled for this store.",
                    "answer": f"The {agent_name} assistant is currently disabled for this store.",
                }

        kwargs = {
            "db": db,
            "business_id": business_id,
            "customer_query": customer_query,
        }
        sig = inspect.signature(agent)
        if customer_name is not None and "customer_name" in sig.parameters:
            kwargs["customer_name"] = customer_name

        result = agent(**kwargs)
        return {
            "status": "success",
            "intent": intent,
            "agent": agent_name,
            "result": result,
        }
