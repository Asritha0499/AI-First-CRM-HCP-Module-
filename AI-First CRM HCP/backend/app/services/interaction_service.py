from datetime import date, datetime, time
from typing import Optional

from sqlalchemy.orm import Session

from app.models.hcp import HCP
from app.models.interaction import Interaction
from app.schemas import InteractionCreate, InteractionUpdate


def search_hcps(db: Session, query: str, limit: int = 10) -> list[HCP]:
    return (
        db.query(HCP)
        .filter(HCP.name.ilike(f"%{query}%"))
        .order_by(HCP.name)
        .limit(limit)
        .all()
    )


def get_or_create_hcp(db: Session, name: str) -> HCP:
    hcp = db.query(HCP).filter(HCP.name.ilike(name.strip())).first()
    if hcp:
        return hcp
    hcp = HCP(name=name.strip())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


def create_interaction(db: Session, data: InteractionCreate) -> Interaction:
    interaction = Interaction(**data.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


def get_interaction(db: Session, interaction_id: int) -> Optional[Interaction]:
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


def update_interaction(db: Session, interaction_id: int, data: InteractionUpdate) -> Optional[Interaction]:
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        return None
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(interaction, key, value)
    db.commit()
    db.refresh(interaction)
    return interaction


def list_interactions(db: Session, hcp_id: Optional[int] = None, limit: int = 20) -> list[Interaction]:
    query = db.query(Interaction).order_by(Interaction.interaction_date.desc())
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    return query.limit(limit).all()


def interaction_to_dict(interaction: Interaction) -> dict:
    return {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "hcp_name": interaction.hcp.name if interaction.hcp else None,
        "interaction_type": interaction.interaction_type,
        "interaction_date": interaction.interaction_date.isoformat() if interaction.interaction_date else None,
        "interaction_time": interaction.interaction_time.strftime("%H:%M:%S") if interaction.interaction_time else None,
        "attendees": interaction.attendees,
        "topics_discussed": interaction.topics_discussed,
        "materials_shared": interaction.materials_shared,
        "samples_distributed": interaction.samples_distributed,
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "raw_summary": interaction.raw_summary,
    }
