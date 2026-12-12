"""
Skill gap analysis + Train / Move / Hire recommendations.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_current_user, get_db, require_employee, require_project_lead
from app.models.project import Project
from app.models.user import User
from app.models.project_requirement import ProjectRequirement
from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill
from app.models.skill import Skill
from app.models.skill_gap_analysis import SkillGapAnalysis
from app.models.learning_path import LearningPath
from app.models.candidate_match import CandidateMatch
from app.schemas.matching import SkillGapOut, TrainMoveHireOut

router = APIRouter(prefix="/gaps", tags=["gap-analysis"])


@router.post("/analyze", response_model=TrainMoveHireOut)
async def analyze_gaps(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    """Compare project requirements against available employee skills."""
    # Verify project exists
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get project requirements
    req_result = await db.execute(
        select(ProjectRequirement, Skill)
        .join(Skill, ProjectRequirement.skill_id == Skill.id)
        .where(ProjectRequirement.project_id == project_id)
    )
    requirements = req_result.all()

    # Clear previous gap analyses
    from sqlalchemy import delete
    await db.execute(delete(SkillGapAnalysis).where(SkillGapAnalysis.project_id == project_id))
    await db.execute(delete(LearningPath).where(LearningPath.project_id == project_id))
    await db.commit()

    train_gaps: List[SkillGapAnalysis] = []
    move_gaps: List[SkillGapAnalysis] = []
    hire_gaps: List[SkillGapAnalysis] = []

    for req, skill in requirements:
        # Count employees with this skill at required proficiency
        emp_count_result = await db.execute(
            select(func.count(EmployeeSkill.id))
            .join(Employee, EmployeeSkill.employee_id == Employee.id)
            .where(
                EmployeeSkill.skill_id == skill.id,
                EmployeeSkill.proficiency >= req.required_proficiency,
                Employee.is_available == True,
            )
        )
        available_count = emp_count_result.scalar() or 0
        gap_count = max(0, req.min_people - available_count)

        # Determine recommendation
        if available_count >= req.min_people:
            recommendation = "move"
            justification = f"{available_count} internal employee(s) available with required proficiency."
            estimated_cost = 0.0
            estimated_duration = "0 weeks"
            move_gaps.append(
                SkillGapAnalysis(
                    project_id=project_id,
                    required_skill=skill.name,
                    available_count=available_count,
                    gap_count=gap_count,
                    recommendation=recommendation,
                    justification=justification,
                    estimated_cost=estimated_cost,
                    estimated_duration=estimated_duration,
                    is_illustrative=True,
                )
            )
        elif available_count > 0:
            recommendation = "train"
            justification = f"{available_count} employee(s) have partial skill; upskilling recommended."
            estimated_cost = 2500.0
            estimated_duration = "4-6 weeks"
            train_gaps.append(
                SkillGapAnalysis(
                    project_id=project_id,
                    required_skill=skill.name,
                    available_count=available_count,
                    gap_count=gap_count,
                    recommendation=recommendation,
                    justification=justification,
                    estimated_cost=estimated_cost,
                    estimated_duration=estimated_duration,
                    is_illustrative=True,
                )
            )
            # Create learning path for the best available employee
            best_emp_result = await db.execute(
                select(EmployeeSkill, Employee)
                .join(Employee, EmployeeSkill.employee_id == Employee.id)
                .where(
                    EmployeeSkill.skill_id == skill.id,
                    Employee.is_available == True,
                )
                .order_by(EmployeeSkill.proficiency.desc())
            )
            best = best_emp_result.first()
            if best:
                es, emp = best
                db.add(
                    LearningPath(
                        employee_id=emp.id,
                        project_id=project_id,
                        missing_skill=skill.name,
                        recommended_course=f"Advanced {skill.name} certification",
                        estimated_weeks=6,
                        estimated_cost=2500.0,
                        status="proposed",
                    )
                )
        else:
            recommendation = "hire"
            justification = f"No internal employees with {skill.name} at required proficiency. External hiring recommended."
            estimated_cost = 15000.0
            estimated_duration = "6-8 weeks"
            hire_gaps.append(
                SkillGapAnalysis(
                    project_id=project_id,
                    required_skill=skill.name,
                    available_count=0,
                    gap_count=req.min_people,
                    recommendation=recommendation,
                    justification=justification,
                    estimated_cost=estimated_cost,
                    estimated_duration=estimated_duration,
                    is_illustrative=True,
                )
            )

    db.add_all(train_gaps + move_gaps + hire_gaps)
    await db.commit()

    def _to_out(gaps: List[SkillGapAnalysis]) -> List[SkillGapOut]:
        return [
            SkillGapOut(
                id=str(g.id),
                project_id=str(g.project_id),
                required_skill=g.required_skill,
                available_count=g.available_count,
                gap_count=g.gap_count,
                recommendation=g.recommendation,
                justification=g.justification,
                estimated_cost=g.estimated_cost,
                estimated_duration=g.estimated_duration,
                is_illustrative=g.is_illustrative,
            )
            for g in gaps
        ]

    return TrainMoveHireOut(
        train=_to_out(train_gaps),
        move=_to_out(move_gaps),
        hire=_to_out(hire_gaps),
    )


@router.get("/recommendations", response_model=TrainMoveHireOut)
async def get_gap_recommendations(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get stored gap analysis recommendations for a project."""
    result = await db.execute(
        select(SkillGapAnalysis).where(SkillGapAnalysis.project_id == project_id)
    )
    gaps = result.scalars().all()

    train = [g for g in gaps if g.recommendation == "train"]
    move = [g for g in gaps if g.recommendation == "move"]
    hire = [g for g in gaps if g.recommendation == "hire"]

    def _to_out(gaps: List[SkillGapAnalysis]) -> List[SkillGapOut]:
        return [
            SkillGapOut(
                id=str(g.id),
                project_id=str(g.project_id),
                required_skill=g.required_skill,
                available_count=g.available_count,
                gap_count=g.gap_count,
                recommendation=g.recommendation,
                justification=g.justification,
                estimated_cost=g.estimated_cost,
                estimated_duration=g.estimated_duration,
                is_illustrative=g.is_illustrative,
            )
            for g in gaps
        ]

    return TrainMoveHireOut(train=_to_out(train), move=_to_out(move), hire=_to_out(hire))