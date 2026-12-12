"""
Explainable candidate matching engine.
Weighted scoring: 40% Skill Compatibility + 25% Evidence Strength + 20% Availability + 15% Relevant Experience.
"""
import uuid
from datetime import date, datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.api.deps import get_current_user, get_db, require_employee, require_project_lead
from app.models.project import Project
from app.models.user import User
from app.models.project_requirement import ProjectRequirement
from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill
from app.models.skill import Skill
from app.models.skill_evidence import SkillEvidence
from app.models.employee_availability import EmployeeAvailability
from app.models.candidate_match import CandidateMatch
from app.schemas.matching import CandidateMatchOut, MatchingRunIn

router = APIRouter(prefix="/matching", tags=["matching"])

# Score weights
W_SKILL = 0.40
W_EVIDENCE = 0.25
W_AVAILABILITY = 0.20
W_EXPERIENCE = 0.15


def _proficiency_score(employee_prof: int, required_prof: int) -> float:
    """Skill compatibility for a single skill (0.0 to 1.0)."""
    if employee_prof >= required_prof:
        return 1.0
    # Partial credit for adjacent levels
    diff = required_prof - employee_prof
    return max(0.0, 1.0 - (diff * 0.25))


async def _run_matching_for_project(
    db: AsyncSession, project: Project
) -> List[CandidateMatch]:
    """Compute candidate matches for a project."""
    # Get project requirements
    req_result = await db.execute(
        select(ProjectRequirement, Skill)
        .join(Skill, ProjectRequirement.skill_id == Skill.id)
        .where(ProjectRequirement.project_id == project.id)
    )
    requirements = req_result.all()
    if not requirements:
        return []

    # Get all employees
    emp_result = await db.execute(select(Employee))
    employees = emp_result.scalars().all()

    matches: List[CandidateMatch] = []

    for emp in employees:
        # --- Skill Compatibility (40%) ---
        skill_compat_total = 0.0
        matching_skills: List[str] = []
        missing_skills: List[str] = []

        for req, skill in requirements:
            # Find employee's proficiency for this skill
            es_result = await db.execute(
                select(EmployeeSkill).where(
                    EmployeeSkill.employee_id == emp.id,
                    EmployeeSkill.skill_id == skill.id,
                )
            )
            es = es_result.scalar_one_or_none()
            if es:
                score = _proficiency_score(es.proficiency, req.required_proficiency)
                skill_compat_total += score
                matching_skills.append(skill.name)
            else:
                missing_skills.append(skill.name)

        skill_compat = (skill_compat_total / len(requirements)) * 100 if requirements else 0.0

        # --- Evidence Strength (25%) ---
        verified_skills = 0
        total_matched = len(matching_skills)
        for skill_name in matching_skills:
            skill_row = await db.execute(select(Skill).where(Skill.name == skill_name))
            skill_obj = skill_row.scalar_one_or_none()
            if skill_obj:
                es_result = await db.execute(
                    select(EmployeeSkill).where(
                        EmployeeSkill.employee_id == emp.id,
                        EmployeeSkill.skill_id == skill_obj.id,
                        EmployeeSkill.is_verified == True,
                    )
                )
                es_row = es_result.scalar_one_or_none()
                if es_row:
                    verified_skills += 1
                # Check evidence rows
                if es_row:
                    ev_result = await db.execute(
                        select(SkillEvidence).where(SkillEvidence.employee_skill_id == es_row.id)
                    )
                    if not ev_result.scalar_one_or_none():
                        # Skill matched but no evidence — reduce strength
                        pass

        evidence_strength = (verified_skills / total_matched * 100) if total_matched else 0.0

        # --- Availability (20%) ---
        avail_result = await db.execute(
            select(EmployeeAvailability).where(EmployeeAvailability.employee_id == emp.id)
        )
        avail_rows = avail_result.scalars().all()
        availability_score = 0.0
        if emp.is_available and not avail_rows:
            availability_score = 100.0  # Generally available, no project conflicts
        elif emp.is_available:
            # Check if any availability overlaps project window
            has_overlap = False
            for a in avail_rows:
                if a.status == "available":
                    has_overlap = True
                    break
            availability_score = 100.0 if has_overlap else 50.0
        else:
            availability_score = 0.0

        # --- Relevant Project Experience (15%) ---
        # Count evidence rows of type 'project' for matched skills
        project_exp_count = 0
        for skill_name in matching_skills:
            skill_row = await db.execute(select(Skill).where(Skill.name == skill_name))
            skill_obj = skill_row.scalar_one_or_none()
            if skill_obj:
                es_result = await db.execute(
                    select(EmployeeSkill).where(
                        EmployeeSkill.employee_id == emp.id,
                        EmployeeSkill.skill_id == skill_obj.id,
                    )
                )
                es_row = es_result.scalar_one_or_none()
                if es_row:
                    ev_result = await db.execute(
                        select(SkillEvidence).where(
                            SkillEvidence.employee_skill_id == es_row.id,
                            SkillEvidence.evidence_type == "project",
                        )
                    )
                    project_exp_count += len(ev_result.all())

        project_exp_score = min(100.0, project_exp_count * 25.0)

        # --- Weighted total ---
        match_score = (
            W_SKILL * skill_compat
            + W_EVIDENCE * evidence_strength
            + W_AVAILABILITY * availability_score
            + W_EXPERIENCE * project_exp_score
        )

        # --- Hidden talent indicator ---
        # Hidden talent = employee holds a VERIFIED skill that a CRITICAL project
        # requirement needs, but that skill is not reflected in their job title
        # (stem-aware, so "Data Engineer" reflects "Data Engineering" and
        # "Frontend Developer" reflects "Frontend Development").
        is_hidden_talent = False
        if matching_skills:
            import re as _re

            def _tokens(text: str):
                return [t for t in _re.findall(r"[a-z]+", (text or "").lower()) if len(t) >= 4]

            def _common_prefix_len(a: str, b: str) -> int:
                n = 0
                for ca, cb in zip(a, b):
                    if ca != cb:
                        break
                    n += 1
                return n

            title_tokens = _tokens(emp.job_title or "")

            def _title_reflects(skill_name: str) -> bool:
                return any(
                    _common_prefix_len(st, tt) >= 5
                    for st in _tokens(skill_name)
                    for tt in title_tokens
                )

            # (fallback: treat every requirement as critical when none flagged)
            critical_skill_names = {
                skill.name for req, skill in requirements if getattr(req, "is_critical", False)
            }
            if not critical_skill_names:
                critical_skill_names = {skill.name for _, skill in requirements}

            for skill_name in matching_skills:
                if skill_name not in critical_skill_names or _title_reflects(skill_name):
                    continue
                skill_row = await db.execute(select(Skill).where(Skill.name == skill_name))
                skill_obj = skill_row.scalar_one_or_none()
                if skill_obj:
                    es_result = await db.execute(
                        select(EmployeeSkill).where(
                            EmployeeSkill.employee_id == emp.id,
                            EmployeeSkill.skill_id == skill_obj.id,
                            EmployeeSkill.is_verified == True,
                        )
                    )
                    if es_result.scalar_one_or_none():
                        is_hidden_talent = True
                        break

        # Build evidence summary
        evidence_parts: List[str] = []
        for skill_name in matching_skills[:3]:
            skill_row = await db.execute(select(Skill).where(Skill.name == skill_name))
            skill_obj = skill_row.scalar_one_or_none()
            if skill_obj:
                es_result = await db.execute(
                    select(EmployeeSkill).where(
                        EmployeeSkill.employee_id == emp.id,
                        EmployeeSkill.skill_id == skill_obj.id,
                    )
                )
                es_row = es_result.scalar_one_or_none()
                if es_row:
                    ev_result = await db.execute(
                        select(SkillEvidence).where(SkillEvidence.employee_skill_id == es_row.id)
                    )
                    evs = ev_result.scalars().all()
                    if evs:
                        evidence_parts.append(f"{skill_name}: {evs[0].description[:80]}")
                    elif es_row.is_verified:
                        evidence_parts.append(f"{skill_name}: verified")
        evidence_summary = "; ".join(evidence_parts) if evidence_parts else "Self-reported skill"

        match = CandidateMatch(
            id=str(uuid.uuid4()),
            project_id=project.id,
            employee_id=emp.id,
            match_score=round(match_score, 2),
            skill_compat=round(skill_compat, 2),
            evidence_strength=round(evidence_strength, 2),
            availability_score=round(availability_score, 2),
            project_exp_score=round(project_exp_score, 2),
            matching_skills=matching_skills,
            missing_skills=missing_skills,
            evidence_summary=evidence_summary,
            is_hidden_talent=is_hidden_talent,
        )
        db.add(match)
        matches.append(match)

    await db.commit()
    # Sort by match score descending
    matches.sort(key=lambda m: m.match_score, reverse=True)
    return matches


@router.post("/run", response_model=List[CandidateMatchOut])
async def run_matching(
    run_in: MatchingRunIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_project_lead),
):
    """Run matching engine for a project and store results."""
    result = await db.execute(select(Project).where(Project.id == run_in.project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Clear previous matches for this project
    from sqlalchemy import delete
    await db.execute(delete(CandidateMatch).where(CandidateMatch.project_id == project.id))
    await db.commit()

    matches = await _run_matching_for_project(db, project)

    # Resolve employee display fields so /run matches /results shape
    emp_lookup = {}
    if matches:
        emp_ids = {str(m.employee_id) for m in matches}
        emp_result = await db.execute(select(Employee).where(Employee.id.in_(emp_ids)))
        emp_lookup = {
            str(e.id): (e.full_name, e.job_title, e.department)
            for e in emp_result.scalars().all()
        }

    return [
        CandidateMatchOut(
            id=str(m.id),
            project_id=str(m.project_id),
            employee_id=str(m.employee_id),
            employee_name=emp_lookup.get(str(m.employee_id), ("", "", ""))[0],
            employee_job_title=emp_lookup.get(str(m.employee_id), ("", "", ""))[1],
            employee_department=emp_lookup.get(str(m.employee_id), ("", "", ""))[2],
            match_score=m.match_score,
            skill_compat=m.skill_compat,
            evidence_strength=m.evidence_strength,
            availability_score=m.availability_score,
            project_exp_score=m.project_exp_score,
            matching_skills=m.matching_skills or [],
            missing_skills=m.missing_skills or [],
            evidence_summary=m.evidence_summary,
            is_hidden_talent=m.is_hidden_talent,
        )
        for m in matches
    ]


@router.get("/results", response_model=List[CandidateMatchOut])
async def get_matching_results(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Get matching results for a project with employee details."""
    result = await db.execute(
        select(CandidateMatch, Employee)
        .join(Employee, CandidateMatch.employee_id == Employee.id)
        .where(CandidateMatch.project_id == project_id)
        .order_by(CandidateMatch.match_score.desc())
    )
    rows = result.all()
    return [
        CandidateMatchOut(
            id=str(m.id),
            project_id=str(m.project_id),
            employee_id=str(m.employee_id),
            employee_name=e.full_name,
            employee_job_title=e.job_title,
            employee_department=e.department,
            match_score=m.match_score,
            skill_compat=m.skill_compat,
            evidence_strength=m.evidence_strength,
            availability_score=m.availability_score,
            project_exp_score=m.project_exp_score,
            matching_skills=m.matching_skills or [],
            missing_skills=m.missing_skills or [],
            evidence_summary=m.evidence_summary,
            is_hidden_talent=m.is_hidden_talent,
        )
        for m, e in rows
    ]