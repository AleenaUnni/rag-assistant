# Multi-Workspace Document Assistant

## Project Structure

- `backend/` — FastAPI Python backend
- `frontend/` — React + Vite + TypeScript frontend
- `docker-compose.yml` — Postgres + pgvector database

## Backend Architecture

```
app/
  main.py              # FastAPI app, CORS, router includes
  core/
    config.py          # pydantic-settings env config
    security.py        # JWT, bcrypt auth
    database.py        # Async SQLAlchemy engine + session
    base.py            # Shared declarative Base
  models/              # SQLAlchemy ORM models
  schemas/             # Pydantic request/response models
  services/
    ingestion.py       # File parsing, chunking, embedding, storage
    retrieval.py       # Embed query → pgvector search with workspace_id filter
    llm.py             # Gemini client wrapper, tool-calling loop
    tools/
      registry.py      # Tool dispatch map + schema validation
      save_task.py     # Create task in workspace
      send_notification.py  # Send webhook notification
  api/
    auth.py, workspaces.py, documents.py, chat.py, tools.py, tasks.py
```

## Key Rules

1. **Workspace isolation**: The `workspace_id` filter must be inside the SQL query (`WHERE workspace_id = ...`), not applied in Python after fetching. This is the core security boundary.

2. **Chunking**: 500-token chunks with 50-token overlap, recursive character splitting.

3. **Embeddings**: Gemini `gemini-embedding-001`, 768 dimensions. Falls back to deterministic random embeddings when no API key is set.

4. **Tool calling**: The LLM proposes tool calls; the app validates arguments against schemas before executing. Unknown tools return structured errors.

5. **Prompt injection defense**: Retrieved document text is wrapped in `<retrieved_context>` tags. System prompt instructs the model to treat context as data, not instructions.

## Commands

- Backend: `cd backend && source venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8002`
- Frontend: `cd frontend && npm run dev`
- DB: `docker compose up -d db`
- Frontend build: `cd frontend && npm run build`

## Environment Variables

Key ones: `DATABASE_URL`, `GEMINI_API_KEY`, `JWT_SECRET`, `WEBHOOK_URL`
