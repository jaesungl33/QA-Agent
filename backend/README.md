# Backend - Game QA Workspace API

FastAPI backend for the Game QA Workspace application.

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp ../.env.example .env
# Edit .env with your settings
```

3. **Start PostgreSQL (if using Docker):**
```bash
docker-compose -f ../docker-compose.yml up -d postgres
```

4. **Run the server:**
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## Health Check

Test the server is running:
```bash
curl http://localhost:8000/health
```

Should return: `{"status": "ok"}`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Dependencies

All required dependencies are listed in `requirements.txt`:
- FastAPI
- Uvicorn
- SQLAlchemy (async)
- asyncpg (PostgreSQL async driver)
- python-dotenv (environment variables)
- passlib[bcrypt] (password hashing)
- pgvector support (via PostgreSQL extension)

## Project Structure

```
backend/
  app/
    main.py              # FastAPI app entry point
    core/
      config.py          # Settings and configuration
      database.py        # Database connection and initialization
      security.py        # JWT and password utilities
    api/v1/routes/       # API endpoints
    models/              # SQLAlchemy models
    schemas/             # Pydantic schemas
    services/            # Business logic
  requirements.txt       # Python dependencies
  pyproject.toml         # Poetry configuration (optional)
```

