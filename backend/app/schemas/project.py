"""Project schemas."""
from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field


class ProjectBase(BaseModel):
    title: str
    description: str
    raw_nl_description: Optional[str] = None
    project_lead_id: Optional[str] = None
    status: str = "draft"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_weeks: Optional[int] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    raw_nl_description: Optional[str] = None
    project_lead_id: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_weeks: Optional[int] = None


class ProjectOut(ProjectBase):
    id: str
    created_at: date  # type: ignore[assignment]

    class Config:
        from_attributes = True


class ProjectRequirementBase(BaseModel):
    skill_id: str
    required_proficiency: int = Field(ge=1, le=5)
    min_people: int = Field(default=1, ge=1)
    is_critical: bool = False


class ProjectRequirementCreate(ProjectRequirementBase):
    pass


class ProjectRequirementOut(ProjectRequirementBase):
    id: str
    project_id: str

    class Config:
        from_attributes = True


class ProjectWithRequirements(ProjectOut):
    requirements: List[ProjectRequirementOut] = []