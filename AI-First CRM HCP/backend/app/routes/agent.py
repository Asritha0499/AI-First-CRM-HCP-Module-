"""Demo all LangGraph agent tools for video walkthrough."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.tools import (
    tool_analyze_sentiment,
    tool_edit_interaction,
    tool_get_interaction_history,
    tool_log_interaction,
    tool_search_hcp,
    tool_suggest_follow_up,
)
from app.database import get_db

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.get("/tools")
def list_tools():
    return {
        "agent": "LangGraph HCP CRM Agent",
        "llm": "Groq gemma2-9b-it",
        "tools": [
            {
                "name": "log_interaction",
                "description": "Extract entities from natural language and log HCP interaction (summarization, sentiment, materials).",
            },
            {
                "name": "edit_interaction",
                "description": "Modify an existing logged interaction record.",
            },
            {
                "name": "search_hcp",
                "description": "Search healthcare professionals by name for pre-call planning.",
            },
            {
                "name": "get_interaction_history",
                "description": "Retrieve past interactions for an HCP to inform next visit.",
            },
            {
                "name": "suggest_follow_up",
                "description": "Proactively suggest follow-up actions based on interaction context.",
            },
            {
                "name": "analyze_sentiment",
                "description": "Analyze HCP sentiment and provide engagement insights.",
            },
        ],
    }


@router.post("/demo")
def demo_all_tools(db: Session = Depends(get_db)):
    """Run all 6 LangGraph tools sequentially for demo/video purposes."""
    results = []

    r1 = tool_search_hcp(db, "Smith")
    results.append({"step": 1, "tool": "search_hcp", "result": r1})

    r2 = tool_log_interaction(
        db,
        {
            "hcp_name": "Dr. Smith",
            "interaction_type": "Meeting",
            "interaction_date": "2025-11-29",
            "topics_discussed": "Product X efficiency",
            "materials_shared": "Brochures",
            "sentiment": "Positive",
        },
        "Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive, and I shared the brochures.",
    )
    interaction_id = r2["interaction"]["id"]
    results.append({"step": 2, "tool": "log_interaction", "result": r2})

    r3 = tool_edit_interaction(
        db,
        interaction_id,
        {"topics_discussed": "Product X efficacy and clinical outcomes", "outcomes": "Agreed to review brochure"},
    )
    results.append({"step": 3, "tool": "edit_interaction", "result": r3})

    r4 = tool_get_interaction_history(db, "Dr. Smith")
    results.append({"step": 4, "tool": "get_interaction_history", "result": r4})

    r5 = tool_suggest_follow_up(db, interaction_id)
    results.append({"step": 5, "tool": "suggest_follow_up", "result": r5})

    r6 = tool_analyze_sentiment(db, interaction_id)
    results.append({"step": 6, "tool": "analyze_sentiment", "result": r6})

    return {"message": "All LangGraph tools executed successfully", "results": results}
