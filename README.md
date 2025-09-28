# Vector Notes

Vector Notes is a full-stack note-taking platform with semantic (vector) search. It exposes a clean REST API designed for ChatGPT actions and includes a React frontend for capturing ideas, browsing notes, and discovering related thoughts.

## Features
- FastAPI backend with SQLite persistence and pluggable embedding providers (hash fallback, optional OpenAI or SentenceTransformers)
- Semantic search endpoint and "find similar" support for instant recall of related notes
- React + Vite frontend styled with Chakra UI for quick capture and discovery workflows
- Docker Compose stack for one-command local deployment
- Lightweight unit test coverage for the vector note service

## Architecture
```text
+-----------------------+        +-----------------------------+
|  Vite + React UI      |  --->  |  FastAPI REST API           |
|  Chakra UI components |        |  CRUD + vector search       |
+-----------------------+        +-----------------------------+
                                              |
                                              v
                               SQLite database (metadata + vectors)
```

## Repository Layout
```text
vector_notes/
|-- backend/
|   |-- app/                # FastAPI application
|   |-- data/               # SQLite data directory (mounted in Docker)
|   |-- tests/              # Pytest suite
|   |-- Dockerfile
|   |-- requirements*.txt
|-- frontend/
|   |-- src/                # React app source
|   |-- Dockerfile
|   |-- nginx.conf          # Production web server config
|-- docker-compose.yml
|-- README.md
```

## Getting Started (local dev)

### Prerequisites
- Python 3.11+
- Node.js 20+
- npm 10+
- (Optional) Docker Engine + Docker Compose

### Backend
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate    # Windows PowerShell
pip install -r requirements-dev.txt
cp .env.example .env        # adjust if needed
uvicorn app.main:app --reload
```
API docs will be available at http://localhost:8000/docs.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
The dev server proxies `/api` requests to the backend and is available at http://localhost:5173.

### Tests
```bash
cd backend
pytest
```

## Docker Deployment
```bash
docker compose up --build
```
- API: http://localhost:8000/api/notes
- Frontend: http://localhost:5173

Configuration highlights:
- `backend/.env.example` documents runtime settings (embedding backend, OpenAI key, etc.).
- The frontend image builds with `VITE_API_BASE_URL=/api` and proxies through Nginx to the API service.
- SQLite data persists via the `backend/data` bind mount.

## API Overview
- `POST /api/notes` – create a note (title, content, tags[])
- `GET /api/notes` – list notes (supports `limit` and `offset`)
- `GET /api/notes/{id}` – retrieve a note
- `PATCH /api/notes/{id}` – update title/content/tags (re-embeds automatically)
- `DELETE /api/notes/{id}` – remove a note
- `POST /api/notes/search` – semantic search (`{"query": str, "top_k": int}`)
- `GET /api/notes/{id}/similar` – related notes by vector similarity (`top_k` query param)
- `GET /health` – basic readiness probe

FastAPI auto-generates OpenAPI at `/docs` (Swagger UI) and `/openapi.json`, making it straightforward to register as a ChatGPT action.

## Embedding Providers
Set `EMBEDDING_BACKEND` to control the vector service:
- `hash` *(default)*: deterministic hashing projection, zero external dependencies.
- `transformer`: loads a local SentenceTransformer model (`TRANSFORMER_MODEL` env var, `sentence-transformers` package required).
- `openai`: uses the OpenAI Embeddings API (`OPENAI_API_KEY` required, `openai` package required).

When switching away from the default hash embedder, install the optional dependency inside the backend environment and rebuild the Docker image if necessary.

## Next Ideas
- Add authentication/authorization for multi-user scenarios
- Introduce background jobs for embedding re-computation at scale
- Expand the vector store to support hybrid keyword + vector search

Happy note taking!
