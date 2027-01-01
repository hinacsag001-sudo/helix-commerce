
class AgentRegistry:
    def __init__(self):
        self._agents = {}

    def register_agent(self, name: str, agent, enabled: bool = True):
        if not name or not name.strip():
            raise ValueError("Agent name cannot be empty.")

        if not callable(agent):
            raise TypeError("Agent must be callable.")

        normalized_name = name.strip().lower()

        if normalized_name in self._agents:
            raise ValueError(
                f"Agent '{normalized_name}' is already registered."
            )

        self._agents[normalized_name] = {
            "agent": agent,
            "enabled": enabled
        }

    def enable_agent(self, name: str):
        normalized_name = name.strip().lower()

        if normalized_name not in self._agents:
            raise KeyError(f"Agent '{normalized_name}' is not registered.")

        self._agents[normalized_name]["enabled"] = True

    def disable_agent(self, name: str):
        normalized_name = name.strip().lower()

        if normalized_name not in self._agents:
            raise KeyError(f"Agent '{normalized_name}' is not registered.")

        self._agents[normalized_name]["enabled"] = False

    def get_agent(self, name: str):
        normalized_name = name.strip().lower()

        agent_info = self._agents.get(normalized_name)

        if agent_info is None or not agent_info["enabled"]:
            return None

        return agent_info["agent"]

    def is_registered(self, name: str) -> bool:
        return name.strip().lower() in self._agents

    def is_enabled(self, name: str) -> bool:
        normalized_name = name.strip().lower()

        agent_info = self._agents.get(normalized_name)

        return (
            agent_info is not None
            and agent_info["enabled"]
        )

    def list_agents(self):
        return {
            name: {
                "enabled": info["enabled"]
            }
            for name, info in self._agents.items()
        }
