# AI-First CRM — HCP Module (Log Interaction Screen)

An AI-first Customer Relationship Management system for life sciences field representatives. Log Healthcare Professional (HCP) interactions via a **structured form** or a **conversational AI chat** powered by **LangGraph** and **Groq (gemma2-9b-it)**.

![Log Interaction Screen](https://img.shields.io/badge/React-18-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green) ![LangGraph](https://img.shields.io/badge/LangGraph-Agent-purple)

## Features

- **Dual input modes**: Structured form (left) + AI chat assistant (right)
- **Auto-population**: Chat extracts HCP name, date, topics, sentiment, materials from natural language
- **LangGraph agent** with 6 tools for sales-related HCP activities
- **PostgreSQL** persistence for HCPs and interactions
- **Google Inter** font, modern life-sciences CRM UI

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Redux Toolkit, Vite |
| Backend | Python, FastAPI |
| AI Agent | LangGraph + LangChain |
| LLM | Groq `gemma2-9b-it` |
| Database | PostgreSQL |

## Project Structure

```
AI-First CRM HCP/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── graph.py      # LangGraph agent (ReAct loop)
│   │   │   └── tools.py      # Tool implementations
│   │   ├── models/           # SQLAlchemy models
│   │   ├── routes/           # FastAPI routes
│   │   ├── schemas/          # Pydantic schemas
│   │   └── services/         # Business logic
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   └── src/
│       ├── components/       # InteractionForm, AIAssistant
│       └── store/            # Redux state
├── docker-compose.yml
└── README.md
```

## LangGraph Agent & Tools

The LangGraph agent orchestrates an **agent → tools → agent** loop. The LLM (Groq gemma2-9b-it) decides which tool to invoke based on user intent.

### Role of the LangGraph Agent

The agent acts as an intelligent CRM co-pilot for field reps:
1. **Understands** natural language interaction summaries
2. **Extracts** entities (HCP name, date, topics, sentiment, materials)
3. **Persists** structured data to PostgreSQL via tools
4. **Proactively suggests** follow-up actions after logging

### Tools (6 total)

| # | Tool | Purpose |
|---|------|---------|
| 1 | **log_interaction** | Extract entities via LLM, summarize, and persist a new HCP interaction |
| 2 | **edit_interaction** | Modify fields on an existing logged interaction |
| 3 | **search_hcp** | Find HCPs by name for pre-call lookup |
| 4 | **get_interaction_history** | Retrieve past interactions for context |
| 5 | **suggest_follow_up** | Recommend proactive next steps (meetings, materials) |
| 6 | **analyze_sentiment** | Analyze Positive/Neutral/Negative sentiment with insights |

## Prerequisites

- **Node.js** 18+
- **Python** 3.11+
- **Docker** (for PostgreSQL) OR local Postgres
- **Groq API key** — [Get one free at console.groq.com](https://console.groq.com/)

## Quick Start

### 1. Clone & configure

```bash
git clone <your-repo-url>
cd "AI-First CRM HCP"

cp backend/.env.example backend/.env
# Edit backend/.env and set GROQ_API_KEY=gsk_...
```

### 2. Start PostgreSQL (Docker)

```bash
docker compose up db -d
```

### 3. Start Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 4. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

### Alternative: Full Docker

```bash
export GROQ_API_KEY=your_key
docker compose up --build
```

## Usage Demo

### Chat-based logging (matches assignment screenshots)

1. Open the app — left side shows the structured form, right side shows AI Assistant
2. Type in chat:
   > Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive, and I shared the brochures.
3. Click **Log** — the agent extracts data and auto-fills:
   - HCP Name: Dr. Smith
   - Topics: Product X efficiency
   - Sentiment: Positive
   - Materials: Brochures

### Demo all LangGraph tools (for video)

```bash
curl -X POST http://localhost:8000/api/agent/demo
```

Or visit `GET http://localhost:8000/api/agent/tools` to list all tools.

### Example chat API

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure"}'
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/hcps` | List/search HCPs |
| GET | `/api/interactions` | List interactions |
| POST | `/api/interactions` | Create interaction (form) |
| PUT | `/api/interactions/{id}` | Update interaction |
| POST | `/api/chat` | LangGraph AI chat |
| GET | `/api/agent/tools` | List agent tools |
| POST | `/api/agent/demo` | Demo all tools |

## Video Recording Checklist

For your 10–15 min submission video, cover:

1. **Frontend walkthrough** — form + chat, show auto-population flow
2. **All 5+ LangGraph tools** — run `POST /api/agent/demo` or demo via chat:
   - Log interaction via chat
   - Edit: "Update interaction #1 topics to include clinical trial data"
   - Search: "Find Dr. Smith"
   - History: "Show interaction history for Dr. Smith"
   - Follow-up: "Suggest follow-up for interaction #1"
   - Sentiment: "Analyze sentiment for interaction #1"
3. **Code structure** — briefly show `agents/graph.py`, `agents/tools.py`, Redux store
4. **Task summary** — AI-first CRM, dual input, LangGraph mandatory

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Groq API token | (required) |
| `GROQ_MODEL` | LLM model | `gemma2-9b-it` |
| `DATABASE_URL` | PostgreSQL connection | `postgresql://crm_user:crm_password@localhost:5432/hcp_crm` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173` |

## License

MIT — Built for Round 1 Assignment Submission.
