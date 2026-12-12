# TalentX Setup Guide

## Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 15+ (or SQLite for local dev)

## Backend Setup

```bash
cd TalentX/backend

# Install dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env
# Edit .env: set DATABASE_URL, SECRET_KEY, optional LLM_API_KEY

# Initialize database (creates tables + seeds 60 demo employees)
python -m app.seed.seed_data

# Start server
python -m uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

### Using PostgreSQL with Docker

```bash
cd TalentX
docker-compose up -d postgres
```

Then set `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/talentx` in `.env`.

## Frontend Setup

```bash
cd TalentX/frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

App: http://localhost:3000

### Production Build

```bash
npm run build
npm start
```

## Full Stack with Docker

```bash
cd TalentX
docker-compose up -d
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Demo Credentials

Any email address / `password123` (demo mode — no real auth verification)

## Sample Data

60 fictional employees are in `sample-data/human-capital-exchange/employees.json`.
The Nimbus Retail demo project is in `sample-data/human-capital-exchange/projects.json`.

Seed data is loaded automatically via `python -m app.seed.seed_data`.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./talentx.db` | Database connection string |
| `SECRET_KEY` | `change-this-secret-key-in-production` | JWT signing key |
| `LLM_API_KEY` | `` (empty) | LLM API key; empty = demo fallback mode |
| `LLM_MODEL` | `gpt-3.5-turbo` | LLM model name |
| `MAX_UPLOAD_MB` | `10` | Max file upload size |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000/api/v1` | Frontend API base URL |