# TalentX Database Migrations

## Overview

TalentX uses [Alembic](https://alembic.sqlalchemy.org/) for database schema migrations. All 15 tables are defined as SQLAlchemy models in `backend/app/models/`.

## Schema

Tables:
1. `users` — authentication & RBAC
2. `employees` — workforce master data
3. `departments` — departments
4. `skills` — canonical skill registry
5. `employee_skills` — employee↔skill mapping
6. `skill_evidence` — evidence per skill claim
7. `certificates` — certificates
8. `projects` — project intake
9. `project_requirements` — AI-extracted project skills
10. `employee_availability` — availability per project
11. `candidate_matches` — explainable matching results
12. `project_assignments` — human-approval assignments
13. `learning_paths` — TRAIN recommendations
14. `skill_gap_analysis` — TRAIN/MOVE/HIRE recommendations
15. `profile_correction_requests` — self-service corrections
16. `audit_logs` — audit trail

## Setup

### Option 1: Automatic table creation (development)

The FastAPI app creates all tables on startup via `Base.metadata.create_all()` in the `startup` event. No migration commands needed for local dev.

### Option 2: Alembic migrations (production)

```bash
cd backend

# Initialize Alembic (already done)
alembic init alembic

# Generate a migration from model changes
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Seed Data

Load the 60-employee synthetic dataset:

```bash
cd backend
python -m app.seed.seed_data
```

This creates:
- 8 departments
- 60 employees (including Priya Sharma — the hidden talent showcase)
- Canonical skills + employee-skill mappings with evidence

Demo credentials: any email / `password123`

## Database

Development defaults to SQLite (`talentx.db`). For production, set `DATABASE_URL` to a PostgreSQL connection string.

## PostgreSQL (Docker)

```bash
docker-compose up -d postgres
```

Then set `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/talentx`.