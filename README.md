# Multi-Workspace Document Assistant (RAG & Tool Calling)

A full-stack Retrieval-Augmented Generation (RAG) application with workspace isolation, document ingestion, grounded chat with citations, and tool calling.

## Features

- **Auth**: Email/password signup and login with JWT
- **Multiple Workspaces**: Create and switch between workspaces; each has isolated documents and chat
- **Document Ingestion**: Upload PDF, DOCX, TXT files → chunk → embed → store in shared vector store
- **Grounded RAG Chat**: Ask questions, get answers from your documents with source citations
- **"I don't know"**: When documents don't contain the answer, the assistant says so
- **Tool Calling**: The assistant can save tasks and send notifications (via webhook)
- **Dashboard**: View documents, chat history, tool-call log, and tasks
- **Workspace Isolation**: Strict workspace-level isolation enforced in the vector query (not post-filtered)

## Tech Stack

| Layer | Choice |
|---|---|
| Backend | FastAPI (Python 3.11+) |
| Frontend | React + Vite + TypeScript |
| Database / Vector store | Postgres + pgvector (via Docker) |
| Auth | Custom JWT (bcrypt) |
| LLM | Google Gemini (via AI Studio) |
| Embeddings | Gemini `gemini-embedding-001` (with deterministic fallback for dev) |
| Hosting | Backend → Render; Frontend → Vercel / Netlify |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (for Postgres + pgvector)

### 1. Clone and set up

```bash
git clone <repo-url>
cd rag-assistant
```

### 2. Start the database

```bash
docker compose up -d db
```

### 3. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy and edit env
cp .env.example .env
# Set GEMINI_API_KEY for LLM features (optional; works with mock fallback)
```

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

## Environment Variables

See `.env.example` for all variables. Key ones:

| Variable | Required | Description |
|---|---|---|
| `DATABASE_URL` | Yes | Postgres connection string |
| `GEMINI_API_KEY` | No* | Google Gemini API key (for LLM + embeddings) |
| `JWT_SECRET` | Yes | Secret for signing JWT tokens |
| `WEBHOOK_URL` | No | Discord/Slack webhook for notifications |

*Without a Gemini API key, the app works with mock embeddings and shows retrieved chunks directly.

## Testing

1. Sign up at `/signup`
2. Create a workspace
3. Upload documents (PDF, DOCX, TXT, MD)
4. Ask questions in chat
5. Try "save a task called ..." to trigger tool calling
6. Create a second workspace, upload different docs, verify isolation

### Isolation test

1. Upload a document with a distinctive fact to Workspace A
2. Switch to Workspace B (with no matching content)
3. Ask for that fact — the assistant should say it doesn't know

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/auth/signup` | Create account |
| POST | `/auth/login` | Sign in |
| GET | `/auth/me` | Current user |
| GET/POST | `/workspaces` | List/Create workspaces |
| GET/DELETE | `/workspaces/{id}` | Get/Delete workspace |
| GET/POST | `/workspaces/{id}/documents` | List/Upload documents |
| DELETE | `/workspaces/{id}/documents/{doc_id}` | Delete document |
| GET/POST | `/workspaces/{id}/chat` | Chat history / Send message |
| GET | `/workspaces/{id}/tools` | Tool call log |
| GET | `/workspaces/{id}/tasks` | Saved tasks |

## Deployment

### Backend (Render)
1. Push to GitHub
2. Create a new Web Service on Render
3. Set build command: `cd backend && pip install -r requirements.txt`
4. Set start command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from `.env.example`

### Frontend (Vercel)
1. Import the `frontend` directory
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Add environment variable: `VITE_API_URL=https://your-backend.onrender.com`
