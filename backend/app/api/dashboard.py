"""
Dashboard analytics endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_current_user, get_db, require_employee
from app.models.employee import Employee
from app.models.user import User
from app.models.employee_skill import EmployeeSkill
from app.models.skill import Skill
from app.models.project import Project
from app.models.project_requirement import ProjectRequirement
from app.models.candidate_match import CandidateMatch
from app.models.skill_gap_analysis import SkillGapAnalysis
from app.schemas.dashboard import DashboardMetrics, SkillDistributionItem, DepartmentAnalyticsItem

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics", response_model=DashboardMetrics)
async def get_metrics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    total_emp = await db.execute(select(func.count(Employee.id)))
    total_skills = await db.execute(select(func.count(Skill.id)))  # canonical skills in registry
    verified = await db.execute(select(func.count(EmployeeSkill.id)).where(EmployeeSkill.is_verified == True))
    active_projects = await db.execute(select(func.count(Project.id)).where(Project.status == "open"))
    hidden_talent = await db.execute(select(func.count(CandidateMatch.id)).where(CandidateMatch.is_hidden_talent == True))
    open_gaps = await db.execute(select(func.count(SkillGapAnalysis.id)).where(SkillGapAnalysis.recommendation == "hire"))

    total_emp_val = total_emp.scalar() or 0
    total_skills_val = total_skills.scalar() or 0
    verified_val = verified.scalar() or 0
    active_val = active_projects.scalar() or 0
    hidden_val = hidden_talent.scalar() or 0
    gaps_val = open_gaps.scalar() or 0

    # Internal fill rate = % of project requirements coverable by available internal
    # employees at the required proficiency (measured from live data, 0.0 if no projects).
    req_result = await db.execute(select(ProjectRequirement))
    all_reqs = req_result.scalars().all()
    covered = 0
    for req in all_reqs:
        cnt_result = await db.execute(
            select(func.count(EmployeeSkill.id))
            .join(Employee, EmployeeSkill.employee_id == Employee.id)
            .where(
                EmployeeSkill.skill_id == req.skill_id,
                EmployeeSkill.proficiency >= req.required_proficiency,
                Employee.is_available == True,
            )
        )
        if (cnt_result.scalar() or 0) >= req.min_people:
            covered += 1
    fill_rate = round((covered / len(all_reqs)) * 100, 1) if all_reqs else 0.0

    # Estimated hiring savings (illustrative)
    estimated_savings = gaps_val * 15000.0

    return DashboardMetrics(
        total_employees=total_emp_val,
        total_skills=total_skills_val,
        verified_skills=verified_val,
        active_projects=active_val,
        hidden_talent_discovered=hidden_val,
        internal_fill_rate=round(fill_rate, 1),
        open_skill_gaps=gaps_val,
        estimated_hiring_savings=round(estimated_savings, 2),
    )


@router.get("/skills-distribution", response_model=List[SkillDistributionItem])
async def skills_distribution(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(EmployeeSkill.skill_id, func.count(EmployeeSkill.id).label("cnt"))
        .group_by(EmployeeSkill.skill_id)
        .order_by(func.count(EmployeeSkill.id).desc())
        .limit(15)
    )
    rows = result.all()
    out = []
    for skill_id, cnt in rows:
        skill_res = await db.execute(select(Skill).where(Skill.id == skill_id))
        skill = skill_res.scalar_one_or_none()
        out.append(SkillDistributionItem(skill=skill.name if skill else "Unknown", count=cnt))
    return out


@router.get("/department-analytics", response_model=List[DepartmentAnalyticsItem])
async def department_analytics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(
        select(
            Employee.department,
            func.count(Employee.id).label("emp_count"),
            func.avg(EmployeeSkill.proficiency).label("avg_prof"),
        )
        .outerjoin(EmployeeSkill, Employee.id == EmployeeSkill.employee_id)
        .group_by(Employee.department)
    )
    rows = result.all()
    return [
        DepartmentAnalyticsItem(
            department=r[0],
            employee_count=r[1] or 0,
            avg_proficiency=round(float(r[2] or 0), 1),
        )
        for r in rows
    ]