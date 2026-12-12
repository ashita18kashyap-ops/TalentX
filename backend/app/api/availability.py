"""
Employee availability endpoints.
"""
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_current_user, get_db, require_employee, require_hr
from app.models.employee import Employee
from app.models.user import User
from app.models.employee_availability import EmployeeAvailability
from app.schemas.availability import (
    EmployeeAvailabilityCreate, EmployeeAvailabilityOut, EmployeeAvailabilityUpdate,
)

router = APIRouter(prefix="/availability", tags=["availability"])


@router.get("/", response_model=List[EmployeeAvailabilityOut])
async def list_availability(
    employee_id: Optional[str] = None,
    project_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    query = select(EmployeeAvailability)
    if employee_id:
        query = query.where(EmployeeAvailability.employee_id == employee_id)
    if project_id:
        query = query.where(EmployeeAvailability.project_id == project_id)
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=EmployeeAvailabilityOut, status_code=status.HTTP_201_CREATED)
async def set_availability(
    avail_in: EmployeeAvailabilityCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    # Resolve target employee: employees set their own; HR/admin must supply employee_id
    from app.models.user import User
    if current_user.role not in ("admin", "hr"):
        emp_result = await db.execute(select(Employee).where(Employee.user_id == current_user.id))
        emp = emp_result.scalar_one_or_none()
        if not emp or (avail_in.employee_id and str(emp.id) != avail_in.employee_id):
            raise HTTPException(status_code=403, detail="Can only set your own availability")
        avail_in.employee_id = str(emp.id)
    elif not avail_in.employee_id:
        raise HTTPException(status_code=400, detail="employee_id is required")

    avail = EmployeeAvailability(**avail_in.model_dump())
    db.add(avail)
    await db.commit()
    await db.refresh(avail)
    return avail


@router.put("/{avail_id}", response_model=EmployeeAvailabilityOut)
async def update_availability(
    avail_id: str,
    avail_in: EmployeeAvailabilityUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    result = await db.execute(select(EmployeeAvailability).where(EmployeeAvailability.id == avail_id))
    avail = result.scalar_one_or_none()
    if not avail:
        raise HTTPException(status_code=404, detail="Availability record not found")

    from app.models.user import User
    if current_user.role not in ("admin", "hr"):
        emp_result = await db.execute(select(Employee).where(Employee.user_id == current_user.id))
        emp = emp_result.scalar_one_or_none()
        if not emp or str(avail.employee_id) != str(emp.id):
            raise HTTPException(status_code=403, detail="Can only update your own availability")

    for field, value in avail_in.model_dump(exclude_unset=True).items():
        setattr(avail, field, value)
    await db.commit()
    await db.refresh(avail)
    return avail