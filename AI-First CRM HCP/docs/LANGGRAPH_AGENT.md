# LangGraph AI Agent — HCP CRM Module

## Role of the LangGraph Agent

The LangGraph agent serves as the **intelligent orchestration layer** between field representatives and the CRM database. Rather than forcing reps to manually fill every form field, the agent:

1. **Interprets natural language** — "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure"
2. **Routes to the correct tool** — decides whether to log, edit, search, or analyze
3. **Extracts structured entities** — HCP name, date, topics, sentiment, materials via LLM
4. **Persists data** — writes to PostgreSQL/SQLite through tool functions
5. **Proactively suggests next steps** — follow-up meetings, materials, objection handling

### Graph Architecture

```
User Message → [Agent Node (LLM)] → Tool Decision
                      ↑                    ↓
                      └──── [Tool Node] ←──┘
                              ↓
                    PostgreSQL Database
```

The agent uses a **ReAct loop** (Reason + Act):
- **Agent node**: Groq `gemma2-9b-it` decides which tool(s) to call
- **Tool node**: Executes the selected tool and returns results
- **Loop**: Agent processes tool output and generates final response

---

## Tools (6 Sales-Related Activities)

### 1. `log_interaction` (Required)

**Purpose**: Capture interaction data from unstructured text.

**How it works**:
- LLM extracts: `hcp_name`, `interaction_type`, `interaction_date`, `topics_discussed`, `sentiment`, `materials_shared`, etc.
- Creates or links HCP record
- Persists interaction to database
- Returns populated form fields to frontend

**Example input**: *"Today I met Dr. Smith, discussed Product X efficiency, positive sentiment, shared brochures."*

**Example output**: Structured interaction record with all fields auto-filled.

---

### 2. `edit_interaction` (Required)

**Purpose**: Modify previously logged interaction data.

**How it works**:
- Accepts `interaction_id` and field updates
- Validates interaction exists
- Applies partial updates (only changed fields)
- Returns updated record

**Example**: *"Update interaction #1 — change topics to include clinical trial data"*

---

### 3. `search_hcp`

**Purpose**: Find healthcare professionals before or during logging.

**How it works**:
- Fuzzy name search against HCP database
- Returns id, name, specialty, institution
- Used for pre-call planning and form autocomplete

**Example**: *"Find Dr. Smith"*

---

### 4. `get_interaction_history`

**Purpose**: Retrieve past interactions for relationship context.

**How it works**:
- Filters by HCP name or returns recent interactions
- Ordered by date descending
- Helps reps prepare for follow-up visits

**Example**: *"Show me past interactions with Dr. Smith"*

---

### 5. `suggest_follow_up`

**Purpose**: Proactive next-step recommendations after logging.

**How it works**:
- Analyzes sentiment, topics, materials from logged interaction
- Generates tailored suggestions:
  - **Positive**: Schedule follow-up, share case studies
  - **Negative**: Medical affairs call, address objections
  - **Neutral**: Summary email, educational materials

**Example**: Triggered after successful log — *"Would you like me to suggest a follow-up action?"*

---

### 6. `analyze_sentiment`

**Purpose**: Deep sentiment analysis with engagement insights.

**How it works**:
- Reads logged interaction sentiment (Positive/Neutral/Negative)
- Returns business insight for sales strategy
- Guides rep on how to approach next touchpoint

**Example**: *"Analyze sentiment for interaction #1"*

---

## LLM Configuration

| Setting | Value |
|---------|-------|
| Provider | Groq |
| Model | `gemma2-9b-it` |
| Temperature | 0.2 (deterministic extraction) |
| Fallback | Regex entity extraction when API key unavailable |

## Demo All Tools

```bash
curl -X POST http://localhost:8000/api/agent/demo
```

This runs all 6 tools sequentially for video demonstration.
