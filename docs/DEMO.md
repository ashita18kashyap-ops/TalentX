# TalentX Demo Guide — Nimbus Retail

## Scenario

Nimbus Retail wins a project: **Demand Forecasting Dashboard**

Required capabilities:
| Role | Proficiency | People |
|------|-------------|--------|
| Data Engineering | Advanced (5) | 1 |
| Time-Series Forecasting | Advanced (5) | 1 |
| Frontend Development | Intermediate (3) | 1 |
| Retail Domain Knowledge | Intermediate (3) | 1 |

Duration: 8 weeks | 4 people needed

## Demo Workflow

### Step 1: Login
- URL: http://localhost:3000/auth/login
- Any email / `password123`
- Select role: Project Lead or HR

### Step 2: Dashboard
- View workforce metrics: 60 employees, skills, fill rate
- See "Hidden Talent Discovered" metric

### Step 3: Project Intake
- URL: http://localhost:3000/projects/intake
- Paste the project description:
  > "We need to build a demand forecasting dashboard for Nimbus Retail. We need a data engineer, a time-series forecasting expert, a frontend developer, and someone with retail domain knowledge."
- AI extracts requirements (demo mode if no LLM key)
- Review and edit extracted skills/proficiency
- Confirm project

### Step 4: Talent Matching
- URL: http://localhost:3000/matching
- Select the Demand Forecasting Dashboard project
- Run matching engine
- Review ranked candidates with explainable scoring:
  - 40% Skill Compatibility
  - 25% Evidence Strength
  - 20% Availability
  - 15% Relevant Experience

### Step 5: Hidden Talent Discovery

**Priya Sharma** (Finance Analyst) appears in the results:
- Job title: Finance Analyst (non-technical)
- Verified skills: Time-Series Forecasting (level 5), Retail Domain Knowledge (level 4)
- Evidence: "Built demand forecasting model for retail project (Nimbus Retail, 2023)"
- Flag: 🚩 Hidden Talent

She would be missed by traditional keyword search on job title, but TalentX discovers her through verified skill evidence.

### Step 6: Skill Gap Analysis
- URL: http://localhost:3000/gaps
- View Train / Move / Hire recommendations:
  - **MOVE**: Data Engineering (3 internal), Frontend Development (2 internal), Retail Domain Knowledge (2 internal)
  - **TRAIN**: Time-Series Forecasting (upskill existing employee, 4-6 weeks, $2,500)
  - **HIRE**: Time-Series Forecasting Advanced (6-8 weeks, $15,000) — illustrative

### Step 7: Assignment Approval
- Project lead requests assignment for selected candidates
- HR reviews and approves/rejects (human approval required — never automatic)

### Step 8: Employee Self-Service
- URL: http://localhost:3000/self-service
- Employee views their profile, adds skills, uploads certificates
- Requests profile corrections (pending HR approval)

## Expected Results

| Metric | Value |
|--------|-------|
| Total employees | 60 |
| Hidden talent discovered | 1 (Priya Sharma) |
| Internal fill rate | ~75% (3 of 4 roles) |
| Open skill gaps | 1 (Time-Series Forecasting Advanced) |

All employee data is synthetic/fictional and labeled as demo data.