"""
Employee management endpoints.
"""
from datetime import date
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.api.deps import get_current_user, get_db, require_hr, require_employee
from app.models.employee import Employee
from app.models.user import User
from app.models.department import Department
from app.schemas.employee import (
    EmployeeCreate, EmployeeOut, EmployeeUpdate, EmployeeFilter, EmployeeWithSkills,
)
from app.schemas.auth import UserOut

router = APIRouter(prefix="/employees", tags=["employees"])


@router.post("/", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
async def create_employee(
    emp_in: EmployeeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Create a new employee (HR/admin only)."""
    result = await db.execute(select(Employee).where(Employee.employee_code == emp_in.employee_code))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Employee code already exists")

    data = emp_in.model_dump()
    if not data.get("user_id"):
        from app.core.security import hash_password
        user = User(
            email=f"{emp_in.employee_code.lower()}@talentx.local",
            password_hash=hash_password("password123"),
            full_name=emp_in.full_name,
            role="employee",
        )
        db.add(user)
        await db.flush()
        data["user_id"] = str(user.id)

    emp = Employee(**data)
    db.add(emp)
    await db.commit()
    await db.refresh(emp)
    return emp


@router.get("/", response_model=List[EmployeeOut])
async def list_employees(
    department: Optional[str] = None,
    job_title: Optional[str] = None,
    skill: Optional[str] = None,
    proficiency: Optional[int] = None,
    is_available: Optional[bool] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """List employees with optional filters."""
    query = select(Employee)
    if department:
        query = query.where(Employee.department == department)
    if job_title:
        query = query.where(Employee.job_title.ilike(f"%{job_title}%"))
    if is_available is not None:
        query = query.where(Employee.is_available == is_available)
    if search:
        query = query.where(
            or_(
                Employee.full_name.ilike(f"%{search}%"),
                Employee.job_title.ilike(f"%{search}%"),
                Employee.employee_code.ilike(f"%{search}%"),
            )
        )
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{employee_id}", response_model=EmployeeOut)
async def get_employee(
    employee_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get a single employee by ID."""
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp


@router.put("/{employee_id}", response_model=EmployeeOut)
async def update_employee(
    employee_id: str,
    emp_in: EmployeeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Update an employee (HR/admin only)."""
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    for field, value in emp_in.model_dump(exclude_unset=True).items():
        setattr(emp, field, value)
    await db.commit()
    await db.refresh(emp)
    return emp


@router.get("/{employee_id}/profile", response_model=EmployeeWithSkills)
async def get_employee_profile(
    employee_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get full employee profile with skills, certificates, availability."""
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Load skills
    from app.models.employee_skill import EmployeeSkill
    from app.models.skill import Skill
    from app.models.certificate import Certificate
    from app.models.employee_availability import EmployeeAvailability

    from sqlalchemy.orm import selectinload
    skills_result = await db.execute(
        select(EmployeeSkill, Skill)
        .join(Skill, EmployeeSkill.skill_id == Skill.id)
        .where(EmployeeSkill.employee_id == employee_id)
        .options(selectinload(EmployeeSkill.evidence))  # eager-load: no lazy IO in async context
    )
    skills = []
    for es, s in skills_result.all():
        skills.append({
            "id": str(es.id),
            "skill_id": str(s.id),
            "skill_name": s.name,
            "category": s.category,
            "proficiency": es.proficiency,
            "source": es.source,
            "confidence": es.confidence,
            "is_verified": es.is_verified,
            "evidence": [
                {
                    "id": str(ev.id),
                    "evidence_type": ev.evidence_type,
                    "description": ev.description,
                    "source_document": ev.source_document,
                    "date": ev.date,
                    "url": ev.url,
                }
                for ev in es.evidence
            ],
        })

    certs_result = await db.execute(select(Certificate).where(Certificate.employee_id == employee_id))
    certificates = [
        {
            "id": str(c.id),
            "name": c.name,
            "issuing_org": c.issuing_org,
            "issue_date": c.issue_date.isoformat() if c.issue_date else None,
            "expiry_date": c.expiry_date.isoformat() if c.expiry_date else None,
            "file_url": c.file_url,
            "skill_ids": c.skill_ids,
        }
        for c in certs_result.scalars().all()
    ]

    avail_result = await db.execute(select(EmployeeAvailability).where(EmployeeAvailability.employee_id == employee_id))
    availability = [
        {
            "id": str(a.id),
            "project_id": str(a.project_id) if a.project_id else None,
            "available_from": a.available_from.isoformat() if a.available_from else None,
            "available_to": a.available_to.isoformat() if a.available_to else None,
            "status": a.status,
        }
        for a in avail_result.scalars().all()
    ]

    return EmployeeWithSkills(
        **{k: v for k, v in emp.__dict__.items() if k not in ("_sa_instance_state",)},
        skills=skills,
        certificates=certificates,
        availability=availability,
    )


@router.get("/departments/list", response_model=List[str])
async def list_departments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get distinct department names."""
    result = await db.execute(select(Employee.department).distinct())
    return [row[0] for row in result.all()]


@router.get("/job-titles/list", response_model=List[str])
async def list_job_titles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get distinct job titles."""
    result = await db.execute(select(Employee.job_title).distinct())
    return [row[0] for row in result.all()]