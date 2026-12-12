"""EmployeeSkill schemas."""
from typing import List, Optional
from pydantic import BaseModel, Field


class EmployeeSkillBase(BaseModel):
    skill_id: str
    proficiency: int = Field(ge=1, le=5)
    source: str = "self"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    is_verified: bool = False


class EmployeeSkillCreate(EmployeeSkillBase):
    pass


class EmployeeSkillUpdate(BaseModel):
    proficiency: Optional[int] = Field(None, ge=1, le=5)
    source: Optional[str] = None
    confidence: Optional[float] = None
    is_verified: Optional[bool] = None


class EmployeeSkillOut(EmployeeSkillBase):
    id: str
    employee_id: str
    evidence: List[dict] = []

    class Config:
        from_attributes = True


class SkillEvidenceBase(BaseModel):
    evidence_type: str
    description: str
    source_document: Optional[str] = None
    project_id: Optional[str] = None
    date: Optional[str] = None
    url: Optional[str] = None


class SkillEvidenceCreate(SkillEvidenceBase):
    pass


class SkillEvidenceOut(SkillEvidenceBase):
    id: str
    employee_skill_id: str

    class Config:
        from_attributes = True