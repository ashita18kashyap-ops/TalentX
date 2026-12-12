"""AI service schemas."""
from typing import List, Optional
from pydantic import BaseModel


class ExtractedSkill(BaseModel):
    name: str
    proficiency: Optional[int] = None
    source: str = "ai"
    confidence: float = 0.0
    evidence: Optional[str] = None


class ExtractedProject(BaseModel):
    name: str
    description: Optional[str] = None
    skills: List[str] = []
    duration: Optional[str] = None


class ExtractedCertificate(BaseModel):
    name: str
    issuing_org: Optional[str] = None
    issue_date: Optional[str] = None


class AISkillExtractionIn(BaseModel):
    text: str
    document_name: Optional[str] = None


class AISkillExtractionOut(BaseModel):
    skills: List[ExtractedSkill] = []
    projects: List[ExtractedProject] = []
    certificates: List[ExtractedCertificate] = []
    is_demo: bool = False


class ProjectRequirementsExtractionIn(BaseModel):
    description: str


class ProjectRequirementsExtractionOut(BaseModel):
    required_skills: List[str] = []
    required_proficiency: dict = {}  # skill_name -> level (1-5)
    num_people: int = 1
    duration_weeks: Optional[int] = None
    availability_requirements: Optional[str] = None
    is_demo: bool = False