# Game QA Workspace

A full-stack SaaS application for Game QA analysis using LLM-powered RAG (Retrieval-Augmented Generation).

## Architecture

- **Backend**: FastAPI (Python, async) with SQLAlchemy and PostgreSQL
- **Vector DB**: pgvector (extension in PostgreSQL)
- **AI Orchestration**: LangChain (prepared for LangGraph)
- **Frontend**: Next.js 14 (App Router) + TypeScript + TailwindCSS + shadcn/ui
- **Auth**: JWT-based email/password authentication

## Features

- **Workspaces**: Multi-workspace support per user
- **Document Upload**: Upload GDDs, code files, and documentation
- **RAG Chat**: Chat with your workspace documents using RAG
- **Feature Analysis**: Parse GDDs, extract features, and analyze implementation status
- **Versioned Analysis**: Track analysis runs with versioning

## Project Structure

```
root/
  backend/
    app/
      api/v1/routes/     # API endpoints
      core/              # Config, database, security
      models/            # SQLAlchemy models
      schemas/           # Pydantic schemas
      services/          # Business logic (ingestion, RAG, analysis)
    pyproject.toml
    requirements.txt
  frontend/
    app/                 # Next.js App Router pages
    components/          # React components
    lib/                 # Utilities and API client
  docker-compose.yml
  .env.example
```

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker and Docker Compose

### Backend Setup

1. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and configure:
```bash
cp ../.env.example .env
# Edit .env with your settings
```

4. Start PostgreSQL with pgvector:
```bash
docker-compose up -d postgres
```

5. Run the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Create `.env.local`:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

3. Run the frontend:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Development

### Backend TODOs

The following services have stubs with clear TODOs for LangChain integration:

- **`app/services/ingestion.py`**: Document ingestion and embedding
- **`app/services/rag.py`**: RAG chain implementation
- **`app/services/analysis_runner.py`**: Feature analysis workflow

### Database Migrations

Models are ready for Alembic. To set up migrations:

```bash
cd backend
alembic init alembic
# Configure alembic.ini with your DATABASE_URL
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## API Endpoints

### Auth
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token

### Workspaces
- `GET /api/v1/workspaces` - List user's workspaces
- `POST /api/v1/workspaces` - Create workspace
- `GET /api/v1/workspaces/{id}` - Get workspace details

### Documents
- `POST /api/v1/workspaces/{id}/documents` - Upload documents
- `GET /api/v1/workspaces/{id}/documents` - List documents

### Chat
- `POST /api/v1/workspaces/{id}/chat` - Chat with workspace

### Analysis
- `POST /api/v1/workspaces/{id}/analysis/run` - Run full analysis
- `GET /api/v1/workspaces/{id}/analysis/current` - Get current analysis
- `POST /api/v1/workspaces/{id}/analysis/features/{feature_id}/rerun` - Rerun feature analysis
- `DELETE /api/v1/workspaces/{id}/analysis/current` - Delete current analysis

## Next Steps

1. Implement LangChain document loaders in `ingestion.py`
2. Set up pgvector embeddings and vector store
3. Implement RAG chain in `rag.py`
4. Build feature extraction and analysis logic in `analysis_runner.py`
5. Add proper error handling and logging
6. Set up Alembic migrations
7. Add tests

## License

MIT
