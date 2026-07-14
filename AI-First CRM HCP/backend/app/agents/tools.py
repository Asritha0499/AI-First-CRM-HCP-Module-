from datetime import date, datetime, time
from typing import Optional

from sqlalchemy.orm import Session

from app.models.hcp import HCP
from app.schemas import InteractionCreate, InteractionUpdate
from app.services.interaction_service import (
    create_interaction,
    get_interaction,
    interaction_to_dict,
    list_interactions,
    search_hcps,
    update_interaction,
    get_or_create_hcp,
)


def tool_search_hcp(db: Session, query: str) -> dict:
    """Search for healthcare professionals by name."""
    results = search_hcps(db, query)
    return {
        "success": True,
        "tool": "search_hcp",
        "results": [
            {
                "id": h.id,
                "name": h.name,
                "specialty": h.specialty,
                "institution": h.institution,
            }
            for h in results
        ],
        "message": f"Found {len(results)} HCP(s) matching '{query}'.",
    }


def tool_log_interaction(db: Session, extracted: dict, raw_summary: str) -> dict:
    """
    Log a new HCP interaction using LLM-extracted structured data.
    Performs entity extraction fields: HCP name, date, topics, sentiment, materials, etc.
    """
    hcp_name = extracted.get("hcp_name") or "Unknown HCP"
    hcp = get_or_create_hcp(db, hcp_name)

    interaction_date = extracted.get("interaction_date")
    if isinstance(interaction_date, str):
        try:
            interaction_date = date.fromisoformat(interaction_date)
        except ValueError:
            interaction_date = date.today()
    elif not interaction_date:
        interaction_date = date.today()

    interaction_time = extracted.get("interaction_time")
    parsed_time: Optional[time] = None
    if isinstance(interaction_time, str) and interaction_time:
        for fmt in ("%H:%M:%S", "%H:%M", "%I:%M %p"):
            try:
                parsed_time = datetime.strptime(interaction_time, fmt).time()
                break
            except ValueError:
                continue

    payload = InteractionCreate(
        hcp_id=hcp.id,
        interaction_type=extracted.get("interaction_type") or "Meeting",
        interaction_date=interaction_date,
        interaction_time=parsed_time,
        attendees=extracted.get("attendees"),
        topics_discussed=extracted.get("topics_discussed"),
        materials_shared=extracted.get("materials_shared"),
        samples_distributed=extracted.get("samples_distributed"),
        sentiment=extracted.get("sentiment") or "Neutral",
        outcomes=extracted.get("outcomes"),
        follow_up_actions=extracted.get("follow_up_actions"),
        raw_summary=raw_summary,
    )
    interaction = create_interaction(db, payload)
    return {
        "success": True,
        "tool": "log_interaction",
        "interaction": interaction_to_dict(interaction),
        "message": (
            "Interaction logged successfully! The details (HCP Name, Date, Sentiment, and Materials) "
            "have been automatically populated based on your summary."
        ),
    }


def tool_edit_interaction(db: Session, interaction_id: int, updates: dict) -> dict:
    """Edit an existing logged interaction with updated field values."""
    update_payload = InteractionUpdate(**{k: v for k, v in updates.items() if v is not None})
    interaction = update_interaction(db, interaction_id, update_payload)
    if not interaction:
        return {
            "success": False,
            "tool": "edit_interaction",
            "message": f"Interaction #{interaction_id} not found.",
        }
    return {
        "success": True,
        "tool": "edit_interaction",
        "interaction": interaction_to_dict(interaction),
        "message": f"Interaction #{interaction_id} updated successfully.",
    }


def tool_get_interaction_history(db: Session, hcp_name: Optional[str] = None, limit: int = 10) -> dict:
    """Retrieve past interaction history for an HCP or all recent interactions."""
    hcp_id = None
    if hcp_name:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name.strip()}%")).first()
        if hcp:
            hcp_id = hcp.id
    interactions = list_interactions(db, hcp_id=hcp_id, limit=limit)
    return {
        "success": True,
        "tool": "get_interaction_history",
        "interactions": [interaction_to_dict(i) for i in interactions],
        "message": f"Retrieved {len(interactions)} interaction(s).",
    }


def tool_suggest_follow_up(db: Session, interaction_id: int) -> dict:
    """Analyze a logged interaction and suggest proactive follow-up actions."""
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        return {
            "success": False,
            "tool": "suggest_follow_up",
            "message": f"Interaction #{interaction_id} not found.",
        }

    suggestions = []
    sentiment = (interaction.sentiment or "Neutral").lower()
    if sentiment == "positive":
        suggestions.append("Schedule a follow-up meeting within 2 weeks to maintain momentum.")
        suggestions.append("Share clinical trial data or case studies relevant to topics discussed.")
    elif sentiment == "negative":
        suggestions.append("Arrange a call with medical affairs to address concerns raised.")
        suggestions.append("Send supporting evidence addressing objections discussed.")
    else:
        suggestions.append("Send a summary email recapping key discussion points.")
        suggestions.append("Share educational materials on topics of interest.")

    if interaction.materials_shared:
        suggestions.append("Follow up to confirm materials were received and review any questions.")
    if not interaction.follow_up_actions:
        suggestions.append("Log a follow-up task in CRM with a target date.")

    return {
        "success": True,
        "tool": "suggest_follow_up",
        "interaction_id": interaction_id,
        "suggestions": suggestions,
        "message": "Would you like me to suggest a specific follow-up action, such as scheduling a meeting?",
    }


def tool_analyze_sentiment(db: Session, interaction_id: int) -> dict:
    """Analyze and return sentiment insights for a logged interaction."""
    interaction = get_interaction(db, interaction_id)
    if not interaction:
        return {
            "success": False,
            "tool": "analyze_sentiment",
            "message": f"Interaction #{interaction_id} not found.",
        }

    sentiment = interaction.sentiment or "Neutral"
    insight_map = {
        "Positive": "HCP showed favorable reception. Good opportunity for deeper engagement.",
        "Neutral": "HCP was receptive but non-committal. Consider targeted educational follow-up.",
        "Negative": "HCP expressed concerns. Prioritize objection handling and evidence sharing.",
    }
    return {
        "success": True,
        "tool": "analyze_sentiment",
        "sentiment": sentiment,
        "insight": insight_map.get(sentiment, insight_map["Neutral"]),
        "interaction_id": interaction_id,
        "message": f"Sentiment analysis: {sentiment}.",
    }
