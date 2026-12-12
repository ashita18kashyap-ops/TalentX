"""Matching & gap analysis schemas."""
from typing import List, Optional
from pydantic import BaseModel


class CandidateMatchOut(BaseModel):
    id: str
    project_id: str
    employee_id: str
    employee_name: str
    employee_job_title: str
    employee_department: str
    match_score: float
    skill_compat: float
    evidence_strength: float
    availability_score: float
    project_exp_score: float
    matching_skills: List[str] = []
    missing_skills: List[str] = []
    evidence_summary: Optional[str] = None
    is_hidden_talent: bool = False

    class Config:
        from_attributes = True


class MatchingRunIn(BaseModel):
    project_id: str


class SkillGapOut(BaseModel):
    id: str
    project_id: str
    required_skill: str
    available_count: int
    gap_count: int
    recommendation: str  # train, move, hire
    justification: Optional[str] = None
    estimated_cost: Optional[float] = None
    estimated_duration: Optional[str] = None
    is_illustrative: bool = True

    class Config:
        from_attributes = True


class TrainMoveHireOut(BaseModel):
    train: List[SkillGapOut] = []
    move: List[SkillGapOut] = []
    hire: List[SkillGapOut] = []