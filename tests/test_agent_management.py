from helixcommerce.api.auth import get_current_user
from helixcommerce.api.main import app
from helixcommerce.database.models import User


def test_list_agents(client):
    response = client.get("/agents/")

    assert response.status_code == 200
    assert response.json()["agents"]["support"]["enabled"] is True


def test_disable_support_agent(client):
    response = client.patch(
        "/agents/support",
        json={"enabled": False}
    )

    assert response.status_code == 200
    assert response.json()["enabled"] is False

    # Verify the setting was persisted.
    list_response = client.get("/agents/")
    assert list_response.json()["agents"]["support"]["enabled"] is False


def test_enable_support_agent(client):
    client.patch(
        "/agents/support",
        json={"enabled": False}
    )

    response = client.patch(
        "/agents/support",
        json={"enabled": True}
    )

    assert response.status_code == 200
    assert response.json()["enabled"] is True


def test_unsupported_agent_returns_404(client):
    response = client.patch(
        "/agents/cart_recovery",
        json={"enabled": False}
    )

    assert response.status_code == 404


def test_non_owner_cannot_manage_agents(client):
    staff_user = User(
        id=2,
        full_name="Staff User",
        email="staff@example.com",
        hashed_password="test-hash",
        role="staff",
        business_id=1
    )

    app.dependency_overrides[get_current_user] = lambda: staff_user

    response = client.get("/agents/")

    assert response.status_code == 403

