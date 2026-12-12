"""
Skill management + normalisation endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_current_user, get_db, require_employee, require_hr
from app.models.skill import Skill
from app.models.employee_skill import EmployeeSkill
from app.models.user import User
from app.schemas.skill import SkillCreate, SkillOut, SkillUpdate, SkillNormaliseIn, SkillNormaliseOut
from app.schemas.employee_skill import (
    EmployeeSkillCreate, EmployeeSkillOut, EmployeeSkillUpdate,
    SkillEvidenceCreate, SkillEvidenceOut,
)

router = APIRouter(prefix="/skills", tags=["skills"])


# --- Canonical skill registry ---

@router.post("/", response_model=SkillOut, status_code=status.HTTP_201_CREATED)
async def create_skill(
    skill_in: SkillCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    from app.models.user import User
    result = await db.execute(select(Skill).where(Skill.name.ilike(skill_in.name)))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Skill already exists")
    skill = Skill(**skill_in.model_dump())
    db.add(skill)
    await db.commit()
    await db.refresh(skill)
    return skill


@router.get("/", response_model=List[SkillOut])
async def list_skills(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(select(Skill))
    return result.scalars().all()


@router.put("/{skill_id}", response_model=SkillOut)
async def update_skill(
    skill_id: str,
    skill_in: SkillUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    for field, value in skill_in.model_dump(exclude_unset=True).items():
        setattr(skill, field, value)
    await db.commit()
    await db.refresh(skill)
    return skill


@router.post("/normalise", response_model=List[SkillNormaliseOut])
async def normalise_skills(
    normalise_in: SkillNormaliseIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """
    Normalise skill name variants to canonical skills.
    Uses exact match on known aliases, falls back to returning the original.
    """
    # Canonical alias map (demo knowledge base)
    ALIASES = {
        "reactjs": "React", "react.js": "React", "react": "React",
        "reactnative": "React Native", "react native": "React Native",
        "nodejs": "Node.js", "node.js": "Node.js", "node": "Node.js",
        "typescript": "TypeScript", "ts": "TypeScript",
        "javascript": "JavaScript", "js": "JavaScript",
        "python": "Python", "py": "Python",
        "postgresql": "PostgreSQL", "postgres": "PostgreSQL",
        "mysql": "MySQL",
        "mongodb": "MongoDB",
        "aws": "Amazon Web Services", "amazon web services": "Amazon Web Services",
        "azure": "Microsoft Azure",
        "gcp": "Google Cloud Platform", "google cloud": "Google Cloud Platform",
        "docker": "Docker", "kubernetes": "Kubernetes", "k8s": "Kubernetes",
        "sql": "SQL", "nosql": "NoSQL",
        "machine learning": "Machine Learning", "ml": "Machine Learning",
        "deep learning": "Deep Learning", "dl": "Deep Learning",
        "nlp": "Natural Language Processing",
        "data engineering": "Data Engineering",
        "data science": "Data Science",
        "time series forecasting": "Time-Series Forecasting",
        "timeseries forecasting": "Time-Series Forecasting",
        "forecasting": "Time-Series Forecasting",
        "reactjs": "React",
        "power bi": "Power BI", "powerbi": "Power BI",
        "tableau": "Tableau",
        "retail domain": "Retail Domain Knowledge",
        "retail": "Retail Domain Knowledge",
        "frontend": "Frontend Development", "front end": "Frontend Development",
        "backend": "Backend Development", "back end": "Backend Development",
        "fullstack": "Fullstack Development", "full stack": "Fullstack Development",
        "devops": "DevOps",
        "ci/cd": "CI/CD",
        "git": "Git",
        "agile": "Agile",
        "scrum": "Scrum",
        "project management": "Project Management",
        "business analysis": "Business Analysis",
        "finance": "Finance",
        "financial analysis": "Financial Analysis",
        "excel": "Microsoft Excel",
        "powerpoint": "Microsoft PowerPoint",
    }

    # Load all canonical skills from DB
    result = await db.execute(select(Skill))
    canonical_skills = {s.name.lower(): s.name for s in result.scalars().all()}

    out: List[SkillNormaliseOut] = []
    for raw in normalise_in.skills:
        key = raw.strip().lower()
        canonical = ALIASES.get(key)
        if not canonical and key in canonical_skills:
            canonical = canonical_skills[key]
        if not canonical:
            canonical = raw.strip()  # fallback: use as-is
        out.append(SkillNormaliseOut(original=raw, canonical=canonical))
    return out


# --- Employee skills ---

@router.get("/employees/{employee_id}", response_model=List[EmployeeSkillOut])
async def get_employee_skills(
    employee_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(EmployeeSkill).where(EmployeeSkill.employee_id == employee_id)
    )
    return result.scalars().all()


@router.post("/employees/{employee_id}", response_model=EmployeeSkillOut, status_code=status.HTTP_201_CREATED)
async def add_employee_skill(
    employee_id: str,
    es_in: EmployeeSkillCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    # Verify employee exists
    from app.models.employee import Employee
    emp_result = await db.execute(select(Employee).where(Employee.id == employee_id))
    if not emp_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Employee not found")

    # Verify skill exists
    skill_result = await db.execute(select(Skill).where(Skill.id == es_in.skill_id))
    if not skill_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Skill not found")

    es = EmployeeSkill(employee_id=employee_id, **es_in.model_dump())
    db.add(es)
    await db.commit()
    await db.refresh(es)
    return es


@router.put("/employees/{employee_id}/skills/{es_id}", response_model=EmployeeSkillOut)
async def update_employee_skill(
    employee_id: str,
    es_id: str,
    es_in: EmployeeSkillUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(EmployeeSkill).where(
            EmployeeSkill.id == es_id, EmployeeSkill.employee_id == employee_id
        )
    )
    es = result.scalar_one_or_none()
    if not es:
        raise HTTPException(status_code=404, detail="Employee skill not found")
    for field, value in es_in.model_dump(exclude_unset=True).items():
        setattr(es, field, value)
    await db.commit()
    await db.refresh(es)
    return es


# --- Skill evidence ---

@router.post("/employees/{employee_id}/skills/{es_id}/evidence", response_model=SkillEvidenceOut, status_code=status.HTTP_201_CREATED)
async def add_skill_evidence(
    employee_id: str,
    es_id: str,
    ev_in: SkillEvidenceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(EmployeeSkill).where(
            EmployeeSkill.id == es_id, EmployeeSkill.employee_id == employee_id
        )
    )
    es = result.scalar_one_or_none()
    if not es:
        raise HTTPException(status_code=404, detail="Employee skill not found")

    ev = SkillEvidence(employee_skill_id=es_id, **ev_in.model_dump())
    db.add(ev)
    await db.commit()
    await db.refresh(ev)
    return ev


@router.get("/employees/{employee_id}/skills/{es_id}/evidence", response_model=List[SkillEvidenceOut])
async def list_skill_evidence(
    employee_id: str,
    es_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(SkillEvidence).where(SkillEvidence.employee_skill_id == es_id)
    )
    return result.scalars().all()