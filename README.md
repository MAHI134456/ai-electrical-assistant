# Volt/Line — AI Maintenance Assistant for Electrical Equipment

Describe a fault in plain language (optionally attach a photo) and get back a structured
diagnosis: possible causes, troubleshooting steps, safety warnings, required tools, spare
parts, estimated repair time, and a confidence score.

```
Input:  "UPS is beeping continuously."
Output: Possible causes → Battery failure / Overload / Charger malfunction
        Steps → Disconnect load → Measure battery voltage → Check battery age → Test charger
        Confidence: 89%
```

**Live demo:** https://ai-electrical-assistant.vercel.app/  
**GitHub:** https://github.com/MAHI134456/ai-electrical-assistant

## Stack

- **Frontend:** Next.js 14 (App Router) + Tailwind CSS + TypeScript
- **Backend:** FastAPI (Python)
- **AI:** OpenAI API (vision-capable, so photos work) or a local Ollama model — with an
  offline rule-based knowledge base as a safety-net fallback that works with **zero API keys**

**Tags:** Next.js · TypeScript · FastAPI · OpenAI

## How the AI layer decides what to use

`backend/app/ai_service.py` checks in this order:

1. `OPENAI_API_KEY` set → calls OpenAI (`gpt-4o-mini` by default, supports photo upload)
2. else `OLLAMA_MODEL` set → calls a local Ollama server (text-only)
3. else, or if the AI call fails/times out → falls back to `backend/app/knowledge_base.py`,
   a small keyword-matched library covering UPS, motors, breakers, transformers, and
   contactors, so the demo works out of the box.

Every response follows the same schema, and `source` in the response tells you whether it
came from `"ai"` or `"knowledge_base"`.

## Run it locally

### 1. Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp .env.example .env   # optionally add OPENAI_API_KEY or OLLAMA_MODEL
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local   # points at http://localhost:8000 by default
npm run dev
```

Visit `http://localhost:3000`.

## Deploy to production

### Backend → Render (free tier)

1. New → Web Service → connect `MAHI134456/ai-electrical-assistant`
2. **Root Directory:** `backend`
3. **Build Command:** `pip install -r requirements.txt`
4. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. **Environment variables** (Render dashboard, never in git):
   - `OPENAI_API_KEY` = your key
   - `OPENAI_MODEL` = `gpt-4o-mini` (or omit to use the default)
   - `FRONTEND_ORIGIN` = `https://ai-electrical-assistant.vercel.app`
6. Deploy → open `https://<your-service>.onrender.com/docs` to confirm it's live.

> **Free-tier note:** the service sleeps after ~15 min of inactivity. The first request
> after a quiet period takes 30–60 s to warm up — that is normal and unrelated to AI
> response time.

### Frontend → Vercel

In **Vercel → Project → Settings → Environment Variables** add:

| Name | Value |
|---|---|
| `NEXT_PUBLIC_API_URL` | `https://<your-service>.onrender.com` |

Then trigger a redeploy (env vars only take effect on a new build).

> **Security:** `OPENAI_API_KEY` belongs only in Render's environment. Never add it to
> Vercel and never use a `NEXT_PUBLIC_` prefix — that would expose it in the browser bundle.

## Project layout

```
ai-electrical-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + routes
│   │   ├── models.py          # Pydantic request/response schemas
│   │   ├── ai_service.py      # OpenAI / Ollama / fallback routing
│   │   └── knowledge_base.py  # offline rule-based fallback
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── app/
    │   ├── page.tsx                    # input console + report UI
    │   ├── layout.tsx, globals.css
    │   └── components/ConfidenceGauge.tsx  # analog-meter confidence dial
    ├── lib/api.ts               # typed API client
    └── .env.local.example
```

## API

`POST /api/diagnose`

```json
{
  "description": "My UPS keeps beeping every 10 seconds.",
  "equipment_type": "UPS",       // optional
  "image_base64": null            // optional
}
```

Returns a `DiagnosisResponse` with `equipment_type`, `summary`, `possible_causes`,
`troubleshooting_steps`, `safety_warnings`, `required_tools`, `spare_parts`,
`estimated_repair_time`, `confidence` (0-100), and `source`.

## Extending this

- **Ollama:** set `OLLAMA_MODEL=llama3.1` (or another local model) in `backend/.env` and
  leave `OPENAI_API_KEY` blank.
- **More knowledge-base entries:** add an `Entry(...)` to `ENTRIES` in
  `backend/app/knowledge_base.py` — no code changes needed elsewhere.
- **Persist diagnoses / history:** add a database layer (SQLite is the easiest starting
  point) and a `GET /api/history` route; the frontend already has a place to add a sidebar.
- **RAG over equipment manuals:** embed manufacturer manuals and pass the top chunks into
  the OpenAI prompt in `ai_service.py` — this is where LangChain/LlamaIndex would slot in.

## Safety note

This tool is a **diagnostic aid**, not a substitute for a qualified electrician's judgment.
It always surfaces safety warnings, but live electrical work carries real risk — follow
proper lockout/tagout, PPE, and local electrical code regardless of what it suggests.
