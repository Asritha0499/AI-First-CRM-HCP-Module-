from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.models import HCP, Interaction  # noqa: F401
from app.routes.agent import router as agent_router
from app.routes.api import router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-First CRM HCP Module",
    description="HCP interaction logging with LangGraph AI agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(agent_router)


@app.on_event("startup")
def seed_data():
    from sqlalchemy.orm import Session

    from app.database import SessionLocal

    db: Session = SessionLocal()
    try:
        if db.query(HCP).count() == 0:
            seed_hcps = [
                HCP(name="Dr. Smith", specialty="Cardiology", institution="Metro General Hospital"),
                HCP(name="Dr. Jane Doe", specialty="Oncology", institution="City Cancer Center"),
                HCP(name="Dr. Robert Chen", specialty="Neurology", institution="University Medical Center"),
            ]
            db.add_all(seed_hcps)
            db.commit()
    finally:
        db.close()
