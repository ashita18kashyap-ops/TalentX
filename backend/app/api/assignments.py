"""
Project assignment endpoints with human approval workflow.
"""
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db, require_employee, require_hr, require_project_lead
from app.models.project import Project
from app.models.employee import Employee
from app.models.user import User
from app.models.project_assignment import ProjectAssignment
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.assignment import (
    ProjectAssignmentCreate, ProjectAssignmentOut, ProjectAssignmentUpdate,
)

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.post("/", response_model=ProjectAssignmentOut, status_code=status.HTTP_201_CREATED)
async def create_assignment(
    assign_in: ProjectAssignmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    """Request an assignment (project lead). Creates pending assignment awaiting HR approval."""
    # Verify project and employee exist
    proj_result = await db.execute(select(Project).where(Project.id == assign_in.project_id))
    if not proj_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")
    emp_result = await db.execute(select(Employee).where(Employee.id == assign_in.employee_id))
    if not emp_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Employee not found")

    assignment = ProjectAssignment(
        project_id=assign_in.project_id,
        employee_id=assign_in.employee_id,
        assigned_by=current_user.full_name,
        status="pending",
        assignment_reason=assign_in.assignment_reason,
    )
    db.add(assignment)
    await db.flush()  # assign UUID so audit log references a real entity_id

    # Audit log
    db.add(AuditLog(
        actor_id=current_user.id,
        action="assignment_requested",
        entity_type="project_assignment",
        entity_id=str(assignment.id),
        new_value={"project_id": assign_in.project_id, "employee_id": assign_in.employee_id, "status": "pending"},
        ip=None,
    ))

    await db.commit()
    await db.refresh(assignment)
    return assignment


@router.get("/", response_model=List[ProjectAssignmentOut])
async def list_assignments(
    project_id: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    query = select(ProjectAssignment)
    if project_id:
        query = query.where(ProjectAssignment.project_id == project_id)
    if status:
        query = query.where(ProjectAssignment.status == status)
    result = await db.execute(query)
    return result.scalars().all()


@router.put("/{assignment_id}/approve", response_model=ProjectAssignmentOut)
async def approve_assignment(
    assignment_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Approve a pending assignment (HR/admin only)."""
    result = await db.execute(select(ProjectAssignment).where(ProjectAssignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending assignments can be approved")

    assignment.status = "approved"
    assignment.approved_by = current_user.full_name
    assignment.approved_at = datetime.now(timezone.utc)

    db.add(AuditLog(
        actor_id=current_user.id,
        action="assignment_approved",
        entity_type="project_assignment",
        entity_id=str(assignment.id),
        new_value={"status": "approved", "approved_by": current_user.full_name},
        ip=None,
    ))

    await db.commit()
    await db.refresh(assignment)
    return assignment


@router.put("/{assignment_id}/reject", response_model=ProjectAssignmentOut)
async def reject_assignment(
    assignment_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Reject a pending assignment (HR/admin only)."""
    result = await db.execute(select(ProjectAssignment).where(ProjectAssignment.id == assignment_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    if assignment.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending assignments can be rejected")

    assignment.status = "rejected"
    assignment.approved_by = current_user.full_name
    assignment.approved_at = datetime.now(timezone.utc)

    db.add(AuditLog(
        actor_id=current_user.id,
        action="assignment_rejected",
        entity_type="project_assignment",
        entity_id=str(assignment.id),
        new_value={"status": "rejected", "approved_by": current_user.full_name},
        ip=None,
    ))

    await db.commit()
    await db.refresh(assignment)
    return assignment