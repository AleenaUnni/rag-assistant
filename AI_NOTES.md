# AI Notes

## AI tools and models used

- **Claude (Anthropic)** — primary coding assistant for generating the full codebase
- **Google Gemini** — the LLM and embedding model used in the app itself
- **GitHub Copilot** — inline completions during development

The work split was roughly:
- AI generated ~90% of the code (boilerplate, CRUD endpoints, React components, styling)
- I made key architectural decisions and reviewed/edited all generated code

## Key decisions I made

1. **Chunking strategy** — Recursive character splitting with 500-token chunks and 50-token overlap. Simple, works well for prose documents, and avoids dependency on tokenizer libraries. The overlap prevents context from being lost at chunk boundaries.

2. **Workspace isolation via SQL WHERE clause** — The workspace_id filter is applied inside the pgvector `<=>` query using raw SQL, not in Python after fetching results. This is the core tenancy boundary and prevents accidental data leaks even if the application code has bugs.

3. **Single shared Base class** — All SQLAlchemy models share one `Base` from `app.core.base`. This ensures Alembic migrations and `create_all` work correctly across all tables, and relationships between models resolve properly.

4. **Mock embedding fallback** — Without a Gemini API key, the app falls back to deterministic random embeddings (seeded on text content). This lets the full pipeline work in development without any paid service.

## Hardest bug / wrong turn

The hardest issue was the Google GenAI SDK's tool format. The initial tools schema was passed as a flat list of function definitions directly in the `tools` parameter. The error message was cryptic — `tools.0.Tool.name - Extra inputs are not permitted` — which didn't clearly indicate the format issue.

The SDK's `Tool` type expects a `function_declarations` wrapper list, not the raw function declarations themselves. The fix required inspecting the SDK source to find that `Tool.model_fields` expects `function_declarations` as the key, with each declaration having `name`, `description`, and `parameters` fields.

## What I'd improve with more time

1. **Hybrid search** — Combine keyword (BM25) with vector search for better retrieval, especially for exact match queries
2. **Streaming** — Stream Gemini tokens via SSE to the frontend for real-time response display
3. **Retrieval debug panel** — Show which chunks were retrieved, their scores, and workspace filter in the UI
4. **Observability** — Per-request token counts, latency, retrieval hit/miss metrics
5. **Multi-step tool use** — Allow the model to call multiple tools sequentially based on prior results
6. **Better error handling** — More granular retry logic for LLM/embedding API failures
7. **Document chunk preview** — Show chunk boundaries and content in the dashboard
