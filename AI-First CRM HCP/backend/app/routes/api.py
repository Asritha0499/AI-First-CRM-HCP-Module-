from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.graph import HCPAgent
from app.database import get_db
from app.models.hcp import HCP
from app.schemas import (
    ChatRequest,
    ChatResponse,
    HCPCreate,
    HCPResponse,
    InteractionCreate,
    InteractionResponse,
    InteractionUpdate,
)
from app.services.interaction_service import (
    create_interaction,
    get_interaction,
    interaction_to_dict,
    list_interactions,
    search_hcps,
    update_interaction,
)

router = APIRouter(prefix="/api", tags=["api"])


def _to_interaction_response(interaction) -> InteractionResponse:
    data = interaction_to_dict(interaction)
    return InteractionResponse(**data)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/hcps", response_model=list[HCPResponse])
def get_hcps(q: Optional[str] = None, db: Session = Depends(get_db)):
    if q:
        return search_hcps(db, q)
    return db.query(HCP).order_by(HCP.name).all()


@router.post("/hcps", response_model=HCPResponse)
def create_hcp(payload: HCPCreate, db: Session = Depends(get_db)):
    hcp = HCP(**payload.model_dump())
    db.add(hcp)
    db.commit()
    db.refresh(hcp)
    return hcp


@router.get("/interactions", response_model=list[InteractionResponse])
def get_interactions(hcp_id: Optional[int] = None, db: Session = Depends(get_db)):
    interactions = list_interactions(db, hcp_id=hcp_id)
    return [_to_interaction_response(i) for i in interactions]


@router.get("/interactions/{interaction_id}", response_model=InteractionResponse)
def get_interaction_by_id(interaction_id: int, db: Session = Depends(get_db)):
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return _to_interaction_response(interaction)


@router.post("/interactions", response_model=InteractionResponse)
def create_interaction_route(payload: InteractionCreate, db: Session = Depends(get_db)):
    interaction = create_interaction(db, payload)
    return _to_interaction_response(interaction)


@router.put("/interactions/{interaction_id}", response_model=InteractionResponse)
def update_interaction_route(
    interaction_id: int,
    payload: InteractionUpdate,
    db: Session = Depends(get_db),
):
    interaction = update_interaction(db, interaction_id, payload)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return _to_interaction_response(interaction)


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    agent = HCPAgent(db)
    history = [h.model_dump() for h in payload.history]
    result = agent.run(payload.message, interaction_id=payload.interaction_id, history=history)
    interaction = None
    if result.get("interaction"):
        interaction = InteractionResponse(**result["interaction"])
    return ChatResponse(
        reply=result["reply"],
        interaction=interaction,
        extracted_fields=result.get("extracted_fields"),
        tool_used=result.get("tool_used"),
    )
