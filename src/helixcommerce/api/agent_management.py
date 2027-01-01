from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import get_current_user
from helixcommerce.api.schemas import AgentConfigurationUpdate
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import (
    AgentConfiguration,
    Business,
    User,
)

router = APIRouter(
    prefix="/agents",
    tags=["Agent Management"]
)

# Only agents that are currently implemented and registered.
SUPPORTED_AGENTS = {
    "support": True,
    "sales": True,
}
def get_business_or_404(db: Session, business_id: int):
    business = (
        db.query(Business)
        .filter(Business.id == business_id)
        .first()
    )

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found."
        )

    return business


def verify_agent_manager(current_user: User):
    if current_user.role not in ("owner", "admin"):
        raise HTTPException(
            status_code=403,
            detail="Only business owners or admins can manage agents."
        )


def test_unsupported_agent_returns_404(client):
    response = client.patch(
        "/agents/cart_recovery",
        json={"enabled": False}
    )

    assert response.status_code == 404
@router.get("/")
def list_agents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    verify_agent_manager(current_user)

    business_id = current_user.business_id
    get_business_or_404(db, business_id)

    configurations = {}

    for agent_name, default_enabled in SUPPORTED_AGENTS.items():
        configuration = db.query(AgentConfiguration).filter(
            AgentConfiguration.business_id == business_id,
            AgentConfiguration.agent_name == agent_name
        ).first()

        if configuration is None:
            configuration = AgentConfiguration(
                business_id=business_id,
                agent_name=agent_name,
                enabled=default_enabled
            )
            db.add(configuration)
            db.flush()

        configurations[agent_name] = {
            "enabled": configuration.enabled
        }

    db.commit()

    return {
        "business_id": business_id,
        "agents": configurations
    }


@router.patch("/{agent_name}")
def update_agent_configuration(
    agent_name: str,
    configuration_data: AgentConfigurationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    verify_agent_manager(current_user)

    agent_name = agent_name.strip().lower()

    if agent_name not in SUPPORTED_AGENTS:
        raise HTTPException(
            status_code=404,
            detail="Agent is not currently available for configuration."
        )

    business_id = current_user.business_id
    get_business_or_404(db, business_id)

    configuration = db.query(AgentConfiguration).filter(
        AgentConfiguration.business_id == business_id,
        AgentConfiguration.agent_name == agent_name
    ).first()

    if configuration is None:
        configuration = AgentConfiguration(
            business_id=business_id,
            agent_name=agent_name,
            enabled=configuration_data.enabled
        )
        db.add(configuration)
    else:
        configuration.enabled = configuration_data.enabled

    db.commit()
    db.refresh(configuration)

    return {
        "message": "Agent configuration updated successfully.",
        "business_id": business_id,
        "agent_name": configuration.agent_name,
        "enabled": configuration.enabled
    }