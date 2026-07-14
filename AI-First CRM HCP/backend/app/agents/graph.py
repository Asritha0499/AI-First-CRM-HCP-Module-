import json
import re
from typing import Annotated, Literal, Optional, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app.agents.tools import (
    tool_analyze_sentiment,
    tool_edit_interaction,
    tool_get_interaction_history,
    tool_log_interaction,
    tool_search_hcp,
    tool_suggest_follow_up,
)
from app.config import settings


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    db: Session
    interaction_id: Optional[int]
    tool_result: Optional[dict]


SYSTEM_PROMPT = """You are an AI assistant for a life sciences CRM helping field representatives manage HCP interactions.

You have access to these tools:
1. log_interaction - Extract and log interaction details from natural language (entity extraction, summarization, sentiment)
2. edit_interaction - Modify an existing logged interaction
3. search_hcp - Search for healthcare professionals by name
4. get_interaction_history - Retrieve past interactions for an HCP
5. suggest_follow_up - Suggest proactive follow-up actions after logging
6. analyze_sentiment - Analyze sentiment of a logged interaction

When the user describes a meeting or interaction in natural language, use log_interaction to extract:
- hcp_name, interaction_type, interaction_date (YYYY-MM-DD), interaction_time
- attendees, topics_discussed, materials_shared, samples_distributed
- sentiment (Positive/Neutral/Negative), outcomes, follow_up_actions

Today's date context: use the user's description; if they say "today", use today's date.

After successfully logging, offer to suggest follow-up actions.
Be concise, professional, and helpful for pharmaceutical field reps."""


def _build_tools(db: Session, interaction_id: Optional[int]):
    @tool
    def log_interaction(
        hcp_name: str,
        topics_discussed: str = "",
        sentiment: str = "Neutral",
        materials_shared: str = "",
        interaction_type: str = "Meeting",
        interaction_date: str = "",
        interaction_time: str = "",
        attendees: str = "",
        samples_distributed: str = "",
        outcomes: str = "",
        follow_up_actions: str = "",
        raw_summary: str = "",
    ) -> str:
        """Log a new HCP interaction with structured data extracted from the user's description."""
        extracted = {
            "hcp_name": hcp_name,
            "topics_discussed": topics_discussed,
            "sentiment": sentiment,
            "materials_shared": materials_shared,
            "interaction_type": interaction_type,
            "interaction_date": interaction_date or None,
            "interaction_time": interaction_time or None,
            "attendees": attendees or None,
            "samples_distributed": samples_distributed or None,
            "outcomes": outcomes or None,
            "follow_up_actions": follow_up_actions or None,
        }
        result = tool_log_interaction(db, extracted, raw_summary or topics_discussed)
        return json.dumps(result)

    @tool
    def edit_interaction(
        interaction_id: int,
        hcp_name: str = "",
        topics_discussed: str = "",
        sentiment: str = "",
        materials_shared: str = "",
        interaction_type: str = "",
        outcomes: str = "",
        follow_up_actions: str = "",
    ) -> str:
        """Edit/update an existing logged interaction by ID."""
        updates = {
            "topics_discussed": topics_discussed or None,
            "sentiment": sentiment or None,
            "materials_shared": materials_shared or None,
            "interaction_type": interaction_type or None,
            "outcomes": outcomes or None,
            "follow_up_actions": follow_up_actions or None,
        }
        if hcp_name:
            from app.services.interaction_service import get_or_create_hcp
            hcp = get_or_create_hcp(db, hcp_name)
            updates["hcp_id"] = hcp.id
        result = tool_edit_interaction(db, interaction_id, updates)
        return json.dumps(result)

    @tool
    def search_hcp(query: str) -> str:
        """Search for healthcare professionals (HCPs) by name."""
        result = tool_search_hcp(db, query)
        return json.dumps(result)

    @tool
    def get_interaction_history(hcp_name: str = "", limit: int = 10) -> str:
        """Get interaction history for an HCP or recent interactions overall."""
        result = tool_get_interaction_history(db, hcp_name or None, limit)
        return json.dumps(result)

    @tool
    def suggest_follow_up(interaction_id: int) -> str:
        """Suggest proactive follow-up actions for a logged interaction."""
        result = tool_suggest_follow_up(db, interaction_id)
        return json.dumps(result)

    @tool
    def analyze_sentiment(interaction_id: int) -> str:
        """Analyze sentiment insights for a logged interaction."""
        result = tool_analyze_sentiment(db, interaction_id)
        return json.dumps(result)

    return [log_interaction, edit_interaction, search_hcp, get_interaction_history, suggest_follow_up, analyze_sentiment]


def _extract_tool_result(messages: list[BaseMessage]) -> Optional[dict]:
    for message in reversed(messages):
        if getattr(message, "type", None) == "tool":
            try:
                return json.loads(message.content)
            except (json.JSONDecodeError, TypeError):
                continue
    return None


def _fallback_extract(message: str) -> dict:
    """Regex-based fallback when LLM tool calling is unavailable."""
    hcp_match = re.search(r"Dr\.?\s+\w+", message, re.I)
    hcp_name = hcp_match.group(0).strip() if hcp_match else "Unknown HCP"

    sentiment = "Neutral"
    lower = message.lower()
    if "positive" in lower:
        sentiment = "Positive"
    elif "negative" in lower:
        sentiment = "Negative"

    materials = ""
    if "brochure" in lower:
        materials = "Brochures"

    topics = ""
    product_match = re.search(r"discussed\s+(.+?)(?:\.\s|The sentiment|, and I|$)", message, re.I)
    if product_match:
        topics = product_match.group(1).strip().rstrip(".")

    from datetime import date
    return {
        "hcp_name": hcp_name,
        "topics_discussed": topics or message,
        "sentiment": sentiment,
        "materials_shared": materials,
        "interaction_type": "Meeting",
        "interaction_date": date.today().isoformat(),
    }


class HCPAgent:
    def __init__(self, db: Session):
        self.db = db
        self.llm = None
        if settings.groq_api_key:
            self.llm = ChatGroq(
                model=settings.groq_model,
                api_key=settings.groq_api_key,
                temperature=0.2,
            )

    def run(self, user_message: str, interaction_id: Optional[int] = None, history: Optional[list] = None) -> dict:
        if not self.llm:
            extracted = _fallback_extract(user_message)
            result = tool_log_interaction(self.db, extracted, user_message)
            return {
                "reply": (
                    "✅ **Interaction logged successfully!** "
                    + "The details (HCP Name, Date, Sentiment, and Materials) have been automatically populated based on your summary."
                    + " Would you like me to suggest a specific follow-up action, such as scheduling a meeting?"
                ),
                "interaction": result.get("interaction"),
                "tool_used": "log_interaction",
            }

        tools = _build_tools(self.db, interaction_id)
        llm_with_tools = self.llm.bind_tools(tools)
        tool_node = ToolNode(tools)

        def call_model(state: AgentState):
            response = llm_with_tools.invoke(state["messages"])
            return {"messages": [response]}

        def should_continue(state: AgentState) -> Literal["tools", "end"]:
            last = state["messages"][-1]
            if hasattr(last, "tool_calls") and last.tool_calls:
                return "tools"
            return "end"

        graph = StateGraph(AgentState)
        graph.add_node("agent", call_model)
        graph.add_node("tools", tool_node)
        graph.set_entry_point("agent")
        graph.add_conditional_edges("agent", should_continue, {"tools": "tools", "end": END})
        graph.add_edge("tools", "agent")
        app = graph.compile()

        messages: list[BaseMessage] = [SystemMessage(content=SYSTEM_PROMPT)]
        if history:
            for item in history[-6:]:
                if item.get("role") == "user":
                    messages.append(HumanMessage(content=item["content"]))
                elif item.get("role") == "assistant":
                    messages.append(AIMessage(content=item["content"]))
        messages.append(HumanMessage(content=user_message))

        final_state = app.invoke({
            "messages": messages,
            "db": self.db,
            "interaction_id": interaction_id,
            "tool_result": None,
        })

        tool_result = _extract_tool_result(final_state["messages"])
        last_ai = next(
            (m for m in reversed(final_state["messages"]) if isinstance(m, AIMessage)),
            None,
        )
        reply = last_ai.content if last_ai and last_ai.content else "Done."

        if tool_result and tool_result.get("success") and tool_result.get("tool") == "log_interaction":
            reply = (
                "✅ **Interaction logged successfully!** "
                + tool_result.get("message", "")
                + " Would you like me to suggest a specific follow-up action, such as scheduling a meeting?"
            )

        return {
            "reply": reply,
            "interaction": tool_result.get("interaction") if tool_result else None,
            "extracted_fields": tool_result,
            "tool_used": tool_result.get("tool") if tool_result else None,
        }
