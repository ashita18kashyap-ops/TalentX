# TalentX — AI-Powered Human Capital Exchange

TalentX helps companies discover hidden skills within their existing workforce. Instead of hiring externally for every new project, TalentX identifies existing employees who already have the required skills — even when their job title doesn't suggest it.

## Main USP

**Hidden Talent Discovery** — Find employees like "Priya, Finance Analyst" who has verified Time-Series Forecasting experience from a previous retail project, despite her non-technical job title.

## Tech Stack

- **Frontend:** Next.js 14, React 18, TypeScript, Tailwind CSS, Recharts, Lucide React
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic
- **Database:** PostgreSQL
- **AI:** LLM API for skill extraction + demo fallback mode (rule-based)

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL (or use SQLite for local dev)

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your DATABASE_URL and optional LLM_API_KEY

# Initialize database (creates tables + seeds demo data)
python -m app.seed.seed_data

# Start server
python -m uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local  # (already configured for localhost:8000)
npm run dev
```

App: http://localhost:3000

### Docker (Full Stack)

```bash
docker-compose up -d
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Demo Walkthrough (Nimbus Retail)

1. **Login** — any email / `password123` (demo mode)
2. **Dashboard** — view workforce metrics: 60 employees, skills, fill rate, hidden talent
3. **Talent Directory** — search/filter 60 fictional employees by department, title, skill
4. **AI Skill Extraction** — upload PDF/DOCX/TXT CVs; AI extracts skills; review before verifying
5. **Project Intake** — enter a natural-language project description; AI extracts requirements
6. **Talent Matching** — ranked candidates with explainable scoring (40/25/20/15); hidden talent indicator
7. **Skill Gap Analysis** — Train / Move / Hire recommendations with illustrative cost/duration
8. **Employee Self-Service** — view profile, add skills, upload certificates, request corrections

### Key Demo Scenario

Project: **Demand Forecasting Dashboard** (Nimbus Retail)
- Required: Data Engineering (Advanced), Time-Series Forecasting (Advanced), Frontend Development (Intermediate), Retail Domain Knowledge (Intermediate)
- Hidden talent discovered: **Priya Sharma, Finance Analyst** — verified Time-Series Forecasting (level 5) from a previous retail project

## Responsible AI

- Every skill requires supporting evidence
- AI-extracted skills are never auto-verified; human approval required
- No protected attributes (gender, age, religion, caste, disability) stored or used
- All assignments require human approval — never automatic
- AI suggestions clearly labeled; demo mode clearly marked

## Project Structure

```
TalentX/
├── backend/              # FastAPI + SQLAlchemy + Alembic
├── frontend/             # Next.js 14 + Tailwind
├── sample-data/          # 60 fictional employees + Nimbus Retail project
├── docs/                 # Architecture, API, Setup, Demo guides
├── docker-compose.yml
├── README.md
├── MIGRATIONS.md
└── .env.example
```

## Development Phases

1. Repository analysis & architecture (complete)
2. Database schema & synthetic data (complete)
3. Backend & authentication (complete)
4. Frontend layout & dashboard (complete)
5. Employee directory & profiles (complete)
6. AI skill extraction & normalisation (complete)
7. Project intake (complete)
8. Talent matching engine (complete)
9. Skill gap analysis (complete)
10. Employee self-service (complete)
11. Nimbus Retail end-to-end demo (complete)
12. Testing & documentation (complete)

## License

MIT — Hackathon demo project.