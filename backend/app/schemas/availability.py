"""Availability schemas."""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class EmployeeAvailabilityBase(BaseModel):
    project_id: Optional[str] = None
    available_from: Optional[date] = None
    available_to: Optional[date] = None
    status: str = "available"


class EmployeeAvailabilityCreate(EmployeeAvailabilityBase):
    employee_id: Optional[str] = None  # required for HR/admin; defaults to own profile for employees


class EmployeeAvailabilityUpdate(BaseModel):
    available_from: Optional[date] = None
    available_to: Optional[date] = None
    status: Optional[str] = None


class EmployeeAvailabilityOut(EmployeeAvailabilityBase):
    id: str
    employee_id: str

    class Config:
        from_attributes = True