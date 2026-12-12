"""Skill schemas."""
from typing import List, Optional
from pydantic import BaseModel


class SkillBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None


class SkillOut(SkillBase):
    id: str

    class Config:
        from_attributes = True


class SkillNormaliseIn(BaseModel):
    skills: List[str]


class SkillNormaliseOut(BaseModel):
    original: str
    canonical: str