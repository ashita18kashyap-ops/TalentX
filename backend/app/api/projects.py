"""
Project CRUD + requirement extraction endpoints.
"""
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db, require_employee, require_project_lead, require_hr
from app.models.project import Project
from app.models.user import User
from app.models.project_requirement import ProjectRequirement
from app.models.skill import Skill
from app.models.employee import Employee
from app.schemas.project import (
    ProjectCreate, ProjectOut, ProjectUpdate, ProjectWithRequirements,
    ProjectRequirementCreate, ProjectRequirementOut,
)
from app.schemas.ai import ProjectRequirementsExtractionOut

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_in: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    data = project_in.model_dump()
    data["project_lead_id"] = data.get("project_lead_id") or str(current_user.id)
    project = Project(**data)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.get("/", response_model=List[ProjectOut])
async def list_projects(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    query = select(Project)
    if status:
        query = query.where(Project.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{project_id}", response_model=ProjectWithRequirements)
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    req_result = await db.execute(
        select(ProjectRequirement, Skill)
        .join(Skill, ProjectRequirement.skill_id == Skill.id)
        .where(ProjectRequirement.project_id == project_id)
    )
    requirements = [
        ProjectRequirementOut(
            id=str(r.id),
            project_id=str(r.project_id),
            skill_id=str(r.skill_id),
            skill_name=s.name,
            required_proficiency=r.required_proficiency,
            min_people=r.min_people,
            is_critical=r.is_critical,
        )
        for r, s in req_result.all()
    ]

    return ProjectWithRequirements(
        **{k: v for k, v in project.__dict__.items() if k not in ("_sa_instance_state",)},
        requirements=requirements,
    )


@router.put("/{project_id}", response_model=ProjectOut)
async def update_project(
    project_id: str,
    project_in: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    for field, value in project_in.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    await db.commit()
    await db.refresh(project)
    return project


@router.post("/{project_id}/requirements", response_model=List[ProjectRequirementOut])
async def add_project_requirements(
    project_id: str,
    reqs: List[ProjectRequirementCreate],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    created = []
    for req in reqs:
        # Resolve skill by name or ID
        skill = await db.execute(select(Skill).where(Skill.id == req.skill_id))
        skill_obj = skill.scalar_one_or_none()
        if not skill_obj:
            # Try by name
            skill_named = await db.execute(select(Skill).where(Skill.name.ilike(req.skill_id)))
            skill_obj = skill_named.scalar_one_or_none()
        if not skill_obj:
            raise HTTPException(status_code=404, detail=f"Skill '{req.skill_id}' not found")

        pr = ProjectRequirement(
            project_id=project_id,
            skill_id=str(skill_obj.id),
            required_proficiency=req.required_proficiency,
            min_people=req.min_people,
            is_critical=req.is_critical,
        )
        db.add(pr)
        created.append(pr)

    await db.commit()
    for pr in created:
        await db.refresh(pr)

    return [
        ProjectRequirementOut(
            id=str(pr.id),
            project_id=str(pr.project_id),
            skill_id=str(pr.skill_id),
            skill_name="",
            required_proficiency=pr.required_proficiency,
            min_people=pr.min_people,
            is_critical=pr.is_critical,
        )
        for pr in created
    ]