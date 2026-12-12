"""Employee schemas."""
from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class EmployeeBase(BaseModel):
    employee_code: str
    full_name: str
    job_title: str
    department: str
    hire_date: date
    manager_id: Optional[str] = None
    location: Optional[str] = None
    is_available: bool = True
    availability_notes: Optional[str] = None


class EmployeeCreate(EmployeeBase):
    user_id: Optional[str] = None  # optional: API auto-creates a linked login user when omitted


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    hire_date: Optional[date] = None
    manager_id: Optional[str] = None
    location: Optional[str] = None
    is_available: Optional[bool] = None
    availability_notes: Optional[str] = None


class EmployeeOut(EmployeeBase):
    id: str
    user_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class EmployeeWithSkills(EmployeeOut):
    skills: List[dict] = []
    certificates: List[dict] = []
    availability: List[dict] = []


class EmployeeFilter(BaseModel):
    department: Optional[str] = None
    job_title: Optional[str] = None
    skill: Optional[str] = None
    proficiency: Optional[int] = None
    is_available: Optional[bool] = None
    search: Optional[str] = None