"""Assignment schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ProjectAssignmentBase(BaseModel):
    project_id: str
    employee_id: str
    assigned_by: Optional[str] = None
    assignment_reason: Optional[str] = None


class ProjectAssignmentCreate(ProjectAssignmentBase):
    pass


class ProjectAssignmentUpdate(BaseModel):
    status: str  # pending, approved, rejected, completed
    approved_by: Optional[str] = None
    assignment_reason: Optional[str] = None


class ProjectAssignmentOut(ProjectAssignmentBase):
    id: str
    status: str
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None

    class Config:
        from_attributes = True