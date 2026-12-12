"""
Profile correction request endpoints (employee self-service).
"""
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db, require_employee, require_hr
from app.models.employee import Employee
from app.models.user import User
from app.models.profile_correction_request import ProfileCorrectionRequest
from app.models.audit_log import AuditLog
from app.models.user import User
from app.schemas.correction import (
    ProfileCorrectionRequestCreate, ProfileCorrectionRequestOut, ProfileCorrectionRequestUpdate,
)

router = APIRouter(prefix="/corrections", tags=["corrections"])


@router.post("/", response_model=ProfileCorrectionRequestOut, status_code=status.HTTP_201_CREATED)
async def request_correction(
    corr_in: ProfileCorrectionRequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Employee requests a profile correction."""
    # Employees can only request corrections for themselves unless HR/admin
    if current_user.role not in ("admin", "hr"):
        emp_result = await db.execute(select(Employee).where(Employee.user_id == current_user.id))
        emp = emp_result.scalar_one_or_none()
        if not emp or str(emp.id) != corr_in.employee_id:
            raise HTTPException(status_code=403, detail="Can only request corrections for your own profile")

    corr = ProfileCorrectionRequest(
        employee_id=corr_in.employee_id,
        field_name=corr_in.field_name,
        current_value=corr_in.current_value,
        proposed_value=corr_in.proposed_value,
        reason=corr_in.reason,
        status="pending",
    )
    db.add(corr)
    await db.flush()  # assign UUID so audit log references a real entity_id

    db.add(AuditLog(
        actor_id=current_user.id,
        action="correction_requested",
        entity_type="profile_correction_request",
        entity_id=str(corr.id),
        new_value={"field_name": corr_in.field_name, "proposed_value": corr_in.proposed_value, "status": "pending"},
        ip=None,
    ))

    await db.commit()
    await db.refresh(corr)
    return corr


@router.get("/", response_model=List[ProfileCorrectionRequestOut])
async def list_corrections(
    employee_id: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    query = select(ProfileCorrectionRequest)
    if employee_id:
        query = query.where(ProfileCorrectionRequest.employee_id == employee_id)
    if status:
        query = query.where(ProfileCorrectionRequest.status == status)
    # Non-HR users see only their own requests
    if current_user.role not in ("admin", "hr"):
        emp_result = await db.execute(select(Employee).where(Employee.user_id == current_user.id))
        emp = emp_result.scalar_one_or_none()
        if emp:
            query = query.where(ProfileCorrectionRequest.employee_id == emp.id)
    result = await db.execute(query)
    return result.scalars().all()


@router.put("/{corr_id}/approve", response_model=ProfileCorrectionRequestOut)
async def approve_correction(
    corr_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Approve a correction request (HR/admin only)."""
    result = await db.execute(select(ProfileCorrectionRequest).where(ProfileCorrectionRequest.id == corr_id))
    corr = result.scalar_one_or_none()
    if not corr:
        raise HTTPException(status_code=404, detail="Correction request not found")
    if corr.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending corrections can be reviewed")

    corr.status = "approved"
    corr.reviewed_by = current_user.full_name
    corr.reviewed_at = datetime.now(timezone.utc)

    # Apply the correction to the employee profile
    emp_result = await db.execute(select(Employee).where(Employee.id == corr.employee_id))
    emp = emp_result.scalar_one_or_none()
    # Allowlist: employees may only correct these profile fields via this workflow
    CORRECTABLE_FIELDS = {"full_name", "job_title", "department", "location", "availability_notes"}
    if emp and corr.field_name in CORRECTABLE_FIELDS:
        setattr(emp, corr.field_name, corr.proposed_value)

    db.add(AuditLog(
        actor_id=current_user.id,
        action="correction_approved",
        entity_type="profile_correction_request",
        entity_id=str(corr.id),
        new_value={"field_name": corr.field_name, "proposed_value": corr.proposed_value, "status": "approved"},
        ip=None,
    ))

    await db.commit()
    await db.refresh(corr)
    return corr


@router.put("/{corr_id}/reject", response_model=ProfileCorrectionRequestOut)
async def reject_correction(
    corr_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_hr),
):
    """Reject a correction request (HR/admin only)."""
    result = await db.execute(select(ProfileCorrectionRequest).where(ProfileCorrectionRequest.id == corr_id))
    corr = result.scalar_one_or_none()
    if not corr:
        raise HTTPException(status_code=404, detail="Correction request not found")
    if corr.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending corrections can be reviewed")

    corr.status = "rejected"
    corr.reviewed_by = current_user.full_name
    corr.reviewed_at = datetime.now(timezone.utc)

    db.add(AuditLog(
        actor_id=current_user.id,
        action="correction_rejected",
        entity_type="profile_correction_request",
        entity_id=str(corr.id),
        new_value={"field_name": corr.field_name, "proposed_value": corr.proposed_value, "status": "rejected"},
        ip=None,
    ))

    await db.commit()
    await db.refresh(corr)
    return corr