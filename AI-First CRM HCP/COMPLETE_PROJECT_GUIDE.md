# AI-First CRM HCP Module — Complete Personal Guide

> **This document is your full reference** for running the project, understanding every part, preparing your video, and submitting the assignment. Read this start to end before your demo and submission.

---

## Table of Contents

1. [What This Project Is](#1-what-this-project-is)
2. [Why We Used Each Technology](#2-why-we-used-each-technology)
3. [Project Folder Structure](#3-project-folder-structure)
4. [Prerequisites (Install First)](#4-prerequisites-install-first)
5. [Step-by-Step: Run Start to End](#5-step-by-step-run-start-to-end)
6. [How to Test Everything Works](#6-how-to-test-everything-works)
7. [LangGraph AI Agent — Role & Architecture](#7-langgraph-ai-agent--role--architecture)
8. [LangGraph Tools (5+ Required)](#8-langgraph-tools-5-required)
9. [How Frontend + Backend + AI Connect](#9-how-frontend--backend--ai-connect)
10. [Common Problems & Fixes](#10-common-problems--fixes)
11. [GitHub Submission Steps](#11-github-submission-steps)
12. [Video Recording Guide (10–15 min)](#12-video-recording-guide-1015-min)
13. [Assignment Deliverables Checklist](#13-assignment-deliverables-checklist)
14. [Quick Command Cheat Sheet](#14-quick-command-cheat-sheet)

---

## 1. What This Project Is

This is an **AI-First CRM module** for **Healthcare Professionals (HCPs)** — built for life science field representatives who visit doctors and need to log every interaction.

### Core requirement from assignment

> Design the **Log Interaction Screen** with flexibility to log via:
> - **Structured form** (left side), OR
> - **Conversational chat** (right side — AI Assistant)

### What happens in the app

| User action | What happens |
|-------------|--------------|
| Types in chat: *"Met Dr. Smith, discussed Product X, positive sentiment, shared brochures"* | LangGraph agent + Groq LLM extract entities → saves to DB → **auto-fills the form** |
| Fills form manually and clicks **Save Interaction** | Data saved directly to database via FastAPI |
| Asks chat: *"Find Dr. Smith"* | Agent calls `search_hcp` tool |
| Asks chat: *"Update interaction #1 topics"* | Agent calls `edit_interaction` tool |

---

## 2. Why We Used Each Technology

| Technology | Why we used it | Where in project |
|------------|----------------|------------------|
| **React** | Assignment requires modern UI; component-based form + chat layout | `frontend/src/` |
| **Redux** | Assignment requires Redux for state; syncs form fields when AI fills them | `frontend/src/store/store.js` |
| **FastAPI** | Assignment requires Python backend; fast, auto API docs | `backend/app/main.py` |
| **LangGraph** | **Mandatory** — orchestrates AI agent tool-calling loop | `backend/app/agents/graph.py` |
| **Groq (gemma2-9b-it)** | **Mandatory** — fast LLM for entity extraction & chat | `backend/app/agents/graph.py` |
| **SQLite (local)** | Easy to run without Docker; data stored in `backend/hcp_crm.db` | `backend/app/database.py` |
| **PostgreSQL (optional)** | Assignment allows MySQL/Postgres; use Docker for production demo | `docker-compose.yml` |
| **Google Inter font** | Assignment UI requirement | `frontend/index.html` |
| **Vite** | Fast React dev server with API proxy to backend | `frontend/vite.config.js` |

---

## 3. Project Folder Structure

```
AI-First CRM HCP/
│
├── frontend/                          # React + Redux UI
│   ├── src/
│   │   ├── components/
│   │   │   ├── InteractionForm.jsx    # Left side — structured form + Save button
│   │   │   └── AIAssistant.jsx        # Right side — chat + Log button
│   │   ├── store/store.js             # Redux state (form, chat messages)
│   │   ├── services/api.js            # Calls backend /api/*
│   │   └── App.jsx                    # Split layout (form | chat)
│   └── package.json
│
├── backend/                           # FastAPI + LangGraph
│   ├── app/
│   │   ├── agents/
│   │   │   ├── graph.py               # LangGraph agent (LLM + tool loop)
│   │   │   └── tools.py               # Tool logic (log, edit, search, etc.)
│   │   ├── models/                    # Database tables (HCP, Interaction)
│   │   ├── routes/
│   │   │   ├── api.py                 # REST + /chat endpoint
│   │   │   └── agent.py               # /agent/demo + /agent/tools
│   │   ├── services/                  # DB business logic
│   │   └── main.py                    # App entry point
│   ├── .env.example                   # Copy to .env and add Groq key
│   ├── requirements.txt
│   └── hcp_crm.db                     # SQLite database (created on first run)
│
├── docs/LANGGRAPH_AGENT.md            # Short agent reference
├── README.md                          # For GitHub reviewers
├── COMPLETE_PROJECT_GUIDE.md          # This file (your personal guide)
└── docker-compose.yml                 # Optional PostgreSQL setup
```

---

## 4. Prerequisites (Install First)

Before running, make sure you have:

| Tool | Check command | Minimum version |
|------|---------------|-----------------|
| **Node.js** | `node --version` | 18+ |
| **npm** | `npm --version` | 9+ |
| **Python** | `python3 --version` | 3.9+ (3.11 recommended) |
| **Groq API key** | Sign up at https://console.groq.com | Free tier works |

---

## 5. Step-by-Step: Run Start to End

### Step 1 — Open project folder

```bash
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP"
```

---

### Step 2 — Configure Groq API key (IMPORTANT for full AI)

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` in any editor and set:

```env
GROQ_API_KEY=gsk_your_actual_key_here
GROQ_MODEL=gemma2-9b-it
DATABASE_URL=sqlite:///./hcp_crm.db
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Why:** Without this key, chat still works using a regex fallback, but **LangGraph + LLM tool calling will not run fully**. For submission video, you **must** have the Groq key set.

---

### Step 3 — Setup & start BACKEND (Terminal 1)

```bash
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP/backend"

# Create virtual environment (only first time)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies (only first time)
pip install -r requirements.txt

# Start backend server
uvicorn app.main:app --reload --port 8000
```

**Success looks like:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**Verify backend:**
- Open browser: http://localhost:8000/api/health
- Should show: `{"status":"ok"}`
- API docs: http://localhost:8000/docs

> **Keep this terminal open.** Do not close it while using the app.

---

### Step 4 — Setup & start FRONTEND (Terminal 2 — new window)

```bash
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP/frontend"

# Install dependencies (only first time)
npm install

# Start frontend dev server
npm run dev
```

**Success looks like:**
```
  VITE v6.x.x  ready in xxx ms
  ➜  Local:   http://localhost:5173/
```

**Open app:**
- Browser: **http://localhost:5173**

> **Keep this terminal open too.**

---

### Step 5 — Use the app

You now have:
- **Frontend** → http://localhost:5173
- **Backend API** → http://localhost:8000
- **API Docs** → http://localhost:8000/docs

---

## 6. How to Test Everything Works

### Test A — Health check

```bash
curl http://localhost:8000/api/health
```

Expected: `{"status":"ok"}`

---

### Test B — Chat auto-fill (main demo flow)

1. Go to http://localhost:5173
2. In **AI Assistant** (right side), type:

   ```
   Today I met with Dr. Smith and discussed product X efficiency. The sentiment was positive, and I shared the brochures.
   ```

3. Click blue **Log** button
4. Check **left form** auto-fills:
   - HCP Name → Dr. Smith
   - Topics → product X efficiency
   - Sentiment → Positive
   - Materials → Brochures

---

### Test C — Manual form save

1. Fill form fields manually on the left
2. Scroll to bottom
3. Click **Save Interaction**
4. See green message: *"Interaction saved successfully!"*

---

### Test D — Demo ALL LangGraph tools (for video)

```bash
curl -X POST http://localhost:8000/api/agent/demo
```

This runs all 6 tools in sequence and returns JSON proof each one worked.

---

### Test E — List all tools

```bash
curl http://localhost:8000/api/agent/tools
```

---

### Test F — Chat via API directly

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Find Dr. Smith"}'
```

---

## 7. LangGraph AI Agent — Role & Architecture

### Role of the LangGraph Agent in Managing HCP Interactions

The LangGraph agent is the **brain** of this CRM. Field reps speak naturally; the agent:

1. **Understands intent** — Is the user logging, editing, searching, or asking for follow-up?
2. **Extracts structured data** — Pulls HCP name, date, topics, sentiment, materials from free text using the LLM
3. **Calls the right tool** — Routes to `log_interaction`, `edit_interaction`, etc.
4. **Persists to database** — Saves via SQLAlchemy to SQLite/PostgreSQL
5. **Responds intelligently** — e.g. *"Interaction logged! Would you like me to suggest a follow-up?"*

### Why LangGraph (not just raw LLM)?

| Without LangGraph | With LangGraph |
|-------------------|----------------|
| LLM returns text only | LLM **decides which tool to call** |
| No database writes | Tools **reliably write to DB** |
| Hard to extend | Easy to add new sales tools |
| Assignment requirement ❌ | Assignment requirement ✅ |

### Architecture diagram

```
User types in chat
       ↓
Frontend (React/Redux) → POST /api/chat
       ↓
FastAPI route (api.py)
       ↓
HCPAgent (graph.py)
       ↓
┌──────────────────────────────────────┐
│  LangGraph ReAct Loop                │
│                                      │
│  [Agent Node]                        │
│   Groq gemma2-9b-it                  │
│   Reads message → picks tool         │
│         ↓                            │
│  [Tool Node]                         │
│   Executes: log_interaction, etc.    │
│         ↓                            │
│  [Agent Node]                        │
│   Formats response for user          │
└──────────────────────────────────────┘
       ↓
Database (hcp_crm.db)
       ↓
Response → Frontend auto-fills form
```

### Key code files

| File | Purpose |
|------|---------|
| `backend/app/agents/graph.py` | LangGraph StateGraph, LLM binding, agent loop |
| `backend/app/agents/tools.py` | Actual tool implementations (DB operations) |
| `backend/app/routes/api.py` | `/chat` endpoint that invokes the agent |
| `backend/app/routes/agent.py` | `/agent/demo` for video demo of all tools |

---

## 8. LangGraph Tools (5+ Required)

Assignment requires **minimum 5 tools**. We implemented **6**.

---

### Tool 1: `log_interaction` ⭐ (Required)

**Purpose:** Capture and save HCP interaction from natural language.

**How it captures data:**

1. User sends unstructured text via chat
2. **Groq LLM (gemma2-9b-it)** performs:
   - **Entity extraction** → HCP name, date, time, topics
   - **Sentiment detection** → Positive / Neutral / Negative
   - **Material identification** → brochures, samples, etc.
   - **Summarization** → condenses long notes into `topics_discussed`
3. Tool creates/finds HCP in database
4. Tool inserts new `Interaction` record
5. Returns structured JSON → frontend fills the form

**Example input:**
```
Today I met with Dr. Smith and discussed product X efficiency.
The sentiment was positive, and I shared the brochures.
```

**Fields extracted & saved:**

| Field | Extracted value |
|-------|-----------------|
| hcp_name | Dr. Smith |
| topics_discussed | product X efficiency |
| sentiment | Positive |
| materials_shared | Brochures |
| interaction_type | Meeting |
| interaction_date | today's date |

**Code location:** `backend/app/agents/tools.py` → `tool_log_interaction()`

**Demo command:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure"}'
```

---

### Tool 2: `edit_interaction` ⭐ (Required)

**Purpose:** Modify an already logged interaction.

**How it allows modification:**

1. User or agent provides `interaction_id` + fields to change
2. Tool loads existing record from database
3. Applies **partial update** — only changed fields are overwritten
4. Saves and returns updated record

**Editable fields:**
- HCP name (re-links to different HCP)
- topics_discussed
- sentiment
- materials_shared
- interaction_type
- outcomes
- follow_up_actions

**Example chat:**
```
Update interaction 1 — change topics to include clinical trial data and set outcomes to agreed to review brochure
```

**Example API (via demo):**
```bash
curl -X POST http://localhost:8000/api/agent/demo
# Step 3 in response shows edit_interaction result
```

**Code location:** `backend/app/agents/tools.py` → `tool_edit_interaction()`

---

### Tool 3: `search_hcp`

**Purpose:** Find healthcare professionals by name — for pre-call planning.

**How it works:**
- Fuzzy search on HCP name in database
- Returns: id, name, specialty, institution

**Example chat:** `Find Dr. Smith`

**Code location:** `backend/app/agents/tools.py` → `tool_search_hcp()`

---

### Tool 4: `get_interaction_history`

**Purpose:** Retrieve past interactions for an HCP — relationship context before next visit.

**How it works:**
- Filter by HCP name OR return all recent interactions
- Ordered by date (newest first)
- Returns full interaction records

**Example chat:** `Show interaction history for Dr. Smith`

**Code location:** `backend/app/agents/tools.py` → `tool_get_interaction_history()`

---

### Tool 5: `suggest_follow_up`

**Purpose:** Proactive sales recommendations after logging an interaction.

**How it works:**
- Reads logged interaction (sentiment, topics, materials)
- Generates tailored suggestions:
  - **Positive** → schedule follow-up, share case studies
  - **Negative** → medical affairs call, address objections
  - **Neutral** → summary email, educational materials

**Example chat:** `Suggest follow-up for interaction 1`

**Code location:** `backend/app/agents/tools.py` → `tool_suggest_follow_up()`

---

### Tool 6: `analyze_sentiment`

**Purpose:** Deep sentiment analysis with business insights for sales strategy.

**How it works:**
- Reads sentiment field from interaction
- Returns engagement insight (e.g. *"HCP showed favorable reception — good opportunity for deeper engagement"*)

**Example chat:** `Analyze sentiment for interaction 1`

**Code location:** `backend/app/agents/tools.py` → `tool_analyze_sentiment()`

---

### Tools summary table (for video/script)

| # | Tool name | Required? | What it does |
|---|-----------|-----------|--------------|
| 1 | log_interaction | ✅ Yes | Extract + save from natural language |
| 2 | edit_interaction | ✅ Yes | Update existing logged data |
| 3 | search_hcp | ✅ Yes (5th tool) | Find HCP by name |
| 4 | get_interaction_history | Extra | Past interactions |
| 5 | suggest_follow_up | Extra | Proactive next steps |
| 6 | analyze_sentiment | Extra | Sentiment insights |

---

## 9. How Frontend + Backend + AI Connect

```
┌─────────────────────────────────────────────────────────────┐
│  BROWSER — http://localhost:5173                            │
│                                                             │
│  ┌─────────────────────┐  ┌─────────────────────────────┐  │
│  │ InteractionForm.jsx │  │ AIAssistant.jsx             │  │
│  │ (Redux form state)  │  │ User types → clicks Log     │  │
│  └─────────┬───────────┘  └──────────────┬──────────────┘  │
│            │                              │                 │
│            │         api.js               │                 │
│            └──────────────┬───────────────┘                 │
└───────────────────────────┼─────────────────────────────────┘
                            │ HTTP requests
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  BACKEND — http://localhost:8000                            │
│                                                             │
│  POST /api/chat          → HCPAgent (LangGraph)             │
│  POST /api/interactions  → Direct form save                 │
│  POST /api/agent/demo    → Demo all tools                   │
│                            ↓                                │
│                     hcp_crm.db (SQLite)                     │
└─────────────────────────────────────────────────────────────┘
```

### Two save paths

| Path | Button | Endpoint | Uses LangGraph? |
|------|--------|----------|-----------------|
| Chat | **Log** (right) | `POST /api/chat` | ✅ Yes |
| Form | **Save Interaction** (left) | `POST /api/interactions` | ❌ No (direct API) |

Both paths write to the same database — this satisfies the assignment requirement of **dual input modes**.

---

## 10. Common Problems & Fixes

### ❌ `ERROR: Address already in use` (port 8000)

**Cause:** Backend already running from a previous session.

**Fix option 1 — Use existing server:**
```bash
curl http://localhost:8000/api/health
# If {"status":"ok"} — you're good, don't start again
```

**Fix option 2 — Kill and restart:**
```bash
lsof -ti :8000 | xargs kill
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP/backend"
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

---

### ❌ `cd: no such file or directory: backend`

**Cause:** You're already inside the `backend` folder.

**Fix:** Skip `cd backend`, run commands directly:
```bash
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

---

### ❌ Chat returns error / 500

**Cause:** Missing or invalid Groq API key.

**Fix:**
1. Check `backend/.env` has `GROQ_API_KEY=gsk_...`
2. Restart backend after editing `.env`

---

### ❌ Form doesn't auto-fill after chat

**Fix:**
1. Check backend is running: http://localhost:8000/api/health
2. Open browser DevTools (F12) → Network tab → check `/api/chat` response
3. Refresh page and try again

---

### ❌ Save Interaction button disabled

**Cause:** HCP Name is empty (required field).

**Fix:** Enter at least an HCP name, then click Save.

---

## 11. GitHub Submission Steps

### Step 1 — Create GitHub repository

1. Go to https://github.com/new
2. Name: `ai-first-crm-hcp` (or similar)
3. Set to **Public**
4. Do NOT add README (we already have one)

### Step 2 — Push code from your machine

```bash
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP"

git init
git add .
git commit -m "AI-First CRM HCP Module — Log Interaction Screen with LangGraph agent"

git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-first-crm-hcp.git
git push -u origin main
```

> **Important:** Never commit `backend/.env` (contains API key). It is already in `.gitignore`.

### Step 3 — Verify on GitHub

Your repo should contain:
- `frontend/` folder
- `backend/` folder
- `README.md`
- `docker-compose.yml`

### Step 4 — Submit link

Go to: https://forms.gle/XdvLNBJkbdVDGADM8

Paste your GitHub repo URL.

---

## 12. Video Recording Guide (10–15 min)

### Suggested timeline

| Time | What to show | What to say |
|------|--------------|-------------|
| 0:00–1:00 | Project intro | "This is an AI-First CRM for HCP interactions built with React, Redux, FastAPI, LangGraph, and Groq gemma2-9b-it" |
| 1:00–4:00 | Frontend walkthrough | Show form + chat layout, Google Inter font, all form fields |
| 4:00–6:00 | Chat demo | Type Dr. Smith message → click Log → form auto-fills |
| 6:00–8:00 | Form demo | Manual entry → Save Interaction button |
| 8:00–10:00 | All LangGraph tools | Run `curl -X POST http://localhost:8000/api/agent/demo` in terminal, show JSON output |
| 10:00–12:00 | Code walkthrough | Show `graph.py`, `tools.py`, `store.js`, `InteractionForm.jsx` |
| 12:00–14:00 | Architecture explanation | Explain agent → tools → DB loop |
| 14:00–15:00 | Task summary | Dual input, LangGraph mandatory, 6 sales tools, life sciences CRM |

### Commands to run live in video

```bash
# 1. Show all tools listed
curl http://localhost:8000/api/agent/tools

# 2. Demo all 6 tools working
curl -X POST http://localhost:8000/api/agent/demo

# 3. Live chat test
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure"}'
```

### What to explain about the task (closing summary)

> "The assignment asked for an AI-first CRM where field reps can log HCP interactions either through a structured form or natural language chat. LangGraph orchestrates the AI agent to call specific tools — log, edit, search, history, follow-up, and sentiment analysis — powered by Groq's gemma2-9b-it model. The chat extracts entities and auto-populates the form, making data entry faster for pharmaceutical sales representatives."

---

## 13. Assignment Deliverables Checklist

### Deliverable 1 — GitHub Submission

- [ ] Frontend code in repo (`frontend/`)
- [ ] Backend code in repo (`backend/`)
- [ ] `README.md` with run instructions
- [ ] Repo link submitted at https://forms.gle/XdvLNBJkbdVDGADM8
- [ ] `.env` NOT committed (API key safe)

### Deliverable 2 — Video Recording (10–15 min)

- [ ] Frontend walkthrough (form + chat working)
- [ ] Demo of all 5+ LangGraph tools (`/api/agent/demo`)
- [ ] Code structure explanation (`graph.py`, `tools.py`, Redux)
- [ ] Brief task summary (AI-first, dual input, LangGraph + LLM)
- [ ] Video uploaded and link submitted in Google Form

### Technical requirements met

- [ ] React UI with Redux ✅
- [ ] FastAPI backend ✅
- [ ] LangGraph agent ✅
- [ ] Groq gemma2-9b-it LLM ✅
- [ ] Database (SQLite local / PostgreSQL via Docker) ✅
- [ ] Google Inter font ✅
- [ ] Log Interaction tool ✅
- [ ] Edit Interaction tool ✅
- [ ] 3+ additional sales tools ✅ (search_hcp, get_interaction_history, suggest_follow_up, analyze_sentiment)

---

## 14. Quick Command Cheat Sheet

```bash
# ─── FIRST TIME SETUP ───
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP"
cp backend/.env.example backend/.env
# Edit backend/.env → add GROQ_API_KEY

cd backend && python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cd ../frontend && npm install

# ─── EVERY TIME YOU RUN ───
# Terminal 1 — Backend
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP/backend"
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend
cd "/Users/yourPcPath/Desktop/AI-First CRM HCP/frontend"
npm run dev

# ─── OPEN IN BROWSER ───
# App:      http://localhost:5173
# API docs: http://localhost:8000/docs
# Health:   http://localhost:8000/api/health

# ─── TEST COMMANDS ───
curl http://localhost:8000/api/health
curl http://localhost:8000/api/agent/tools
curl -X POST http://localhost:8000/api/agent/demo

# ─── IF PORT 8000 BUSY ───
lsof -ti :8000 | xargs kill

# ─── GITHUB PUSH ───
git init && git add . && git commit -m "AI-First CRM HCP submission"
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

---

**You are ready to demo, record your video, and submit. Good luck! 🚀**
