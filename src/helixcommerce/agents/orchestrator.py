from helixcommerce.agents.intent_classifier import classify_intent
from helixcommerce.database.models import AgentConfiguration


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

    def handle_request(self, db, business_id: int, customer_query: str):
        if not customer_query or not customer_query.strip():
            return {
                "status": "error",
                "message": "Customer query cannot be empty.",
            }

        intent = classify_intent(customer_query)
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

        # Apply business-specific persistent configuration.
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
                }

        result = agent(
            db=db,
            business_id=business_id,
            customer_query=customer_query,
        )

        return {
            "status": "success",
            "intent": intent,
            "agent": agent_name,
            "result": result,
        }