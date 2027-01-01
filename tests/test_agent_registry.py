
import pytest

from helixcommerce.agents.registry import AgentRegistry


def sample_agent():
    return {"status": "success"}


def test_register_agent():
    registry = AgentRegistry()

    registry.register_agent("support", sample_agent)

    assert registry.is_registered("support")
    assert registry.is_enabled("support")
    assert registry.get_agent("support") is sample_agent


def test_register_disabled_agent():
    registry = AgentRegistry()

    registry.register_agent(
        "support",
        sample_agent,
        enabled=False
    )

    assert registry.is_registered("support")
    assert not registry.is_enabled("support")
    assert registry.get_agent("support") is None


def test_disable_agent():
    registry = AgentRegistry()

    registry.register_agent("support", sample_agent)
    registry.disable_agent("support")

    assert not registry.is_enabled("support")
    assert registry.get_agent("support") is None


def test_enable_agent():
    registry = AgentRegistry()

    registry.register_agent(
        "support",
        sample_agent,
        enabled=False
    )

    registry.enable_agent("support")

    assert registry.is_enabled("support")
    assert registry.get_agent("support") is sample_agent


def test_unknown_agent_raises_error():
    registry = AgentRegistry()

    with pytest.raises(KeyError):
        registry.enable_agent("unknown")


def test_duplicate_agent_registration():
    registry = AgentRegistry()

    registry.register_agent("support", sample_agent)

    with pytest.raises(ValueError):
        registry.register_agent("support", sample_agent)


def test_invalid_agent_registration():
    registry = AgentRegistry()

    with pytest.raises(TypeError):
        registry.register_agent("support", "not a function")


def test_empty_agent_name():
    registry = AgentRegistry()

    with pytest.raises(ValueError):
        registry.register_agent("", sample_agent)


def test_list_agents():
    registry = AgentRegistry()

    registry.register_agent("support", sample_agent)
    registry.register_agent(
        "sales",
        sample_agent,
        enabled=False
    )

    result = registry.list_agents()

    assert result["support"]["enabled"] is True
    assert result["sales"]["enabled"] is False
