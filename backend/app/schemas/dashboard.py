"""Dashboard analytics schemas."""
from typing import List, Optional
from pydantic import BaseModel


class DashboardMetrics(BaseModel):
    total_employees: int
    total_skills: int
    verified_skills: int
    active_projects: int
    hidden_talent_discovered: int
    internal_fill_rate: float
    open_skill_gaps: int
    estimated_hiring_savings: float


class SkillDistributionItem(BaseModel):
    skill: str
    count: int


class DepartmentAnalyticsItem(BaseModel):
    department: str
    employee_count: int
    avg_proficiency: float