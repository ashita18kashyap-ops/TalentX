"""
AI skill extraction & project requirement extraction endpoints.
Supports real LLM API and demo fallback mode.
"""
import json
import re
from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_employee, require_project_lead
from app.core.config import settings
from app.models.user import User
from app.schemas.ai import (
    AISkillExtractionIn, AISkillExtractionOut,
    ExtractedSkill, ExtractedProject, ExtractedCertificate,
    ProjectRequirementsExtractionIn, ProjectRequirementsExtractionOut,
)

router = AI_ROUTER = APIRouter(prefix="/ai", tags=["ai"])

# Canonical skill dictionary for demo fallback
DEMO_SKILLS = [
    "Python", "JavaScript", "TypeScript", "React", "Node.js", "SQL",
    "PostgreSQL", "MongoDB", "Amazon Web Services", "Microsoft Azure",
    "Google Cloud Platform", "Docker", "Kubernetes", "Git",
    "Machine Learning", "Deep Learning", "Natural Language Processing",
    "Data Engineering", "Data Science", "Time-Series Forecasting",
    "Frontend Development", "Backend Development", "Fullstack Development",
    "DevOps", "CI/CD", "Power BI", "Tableau", "Microsoft Excel",
    "Retail Domain Knowledge", "Project Management", "Agile", "Scrum",
    "Business Analysis", "Financial Analysis",
]

PROFICIENCY_KEYWORDS = {
    5: ["expert", "advanced", "master", "architect", "guru", "specialist"],
    4: ["proficient", "experienced", "strong", "solid"],
    3: ["intermediate", "working knowledge", "familiar"],
    2: ["basic", "beginner", "introductory"],
    1: ["awareness", "exposure", "novice"],
}


def _demo_extract_skills(text: str) -> AISkillExtractionOut:
    """Rule-based skill extraction when no LLM key is configured."""
    text_lower = text.lower()
    found_skills: List[ExtractedSkill] = []

    for skill in DEMO_SKILLS:
        if skill.lower() in text_lower:
            # Estimate proficiency from context
            proficiency = 3
            for level, keywords in PROFICIENCY_KEYWORDS.items():
                for kw in keywords:
                    if kw in text_lower:
                        proficiency = level
                        break

            # Find evidence context (sentence containing the skill)
            evidence = ""
            sentences = re.split(r"[.!?]", text)
            for sent in sentences:
                if skill.lower() in sent.lower():
                    evidence = sent.strip()
                    break

            found_skills.append(ExtractedSkill(
                name=skill,
                proficiency=proficiency,
                source="ai",
                confidence=0.75,
                evidence=evidence or f"Mentioned in document: {skill}",
            ))

    return AISkillExtractionOut(
        skills=found_skills,
        projects=[],
        certificates=[],
        is_demo=True,
    )


async def _llm_extract_skills(text: str) -> AISkillExtractionOut:
    """Call LLM API for skill extraction."""
    try:
        import openai
        client = openai.AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        prompt = f"""
        Extract skills, projects, and certificates from the following employee document.
        Return valid JSON with keys: skills (list of {{name, proficiency, evidence}}),
        projects (list of {{name, description}}), certificates (list of {{name, issuing_org}}).
        Proficiency is 1-5. Only include skills explicitly mentioned or clearly implied.

        Document:
        {text[:4000]}
        """
        resp = await client.chat.completions.create(
            model=settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        content = resp.choices[0].message.content or "{}"
        data = json.loads(content)
        return AISkillExtractionOut(
            skills=[ExtractedSkill(**s) for s in data.get("skills", [])],
            projects=[ExtractedProject(**p) for p in data.get("projects", [])],
            certificates=[ExtractedCertificate(**c) for c in data.get("certificates", [])],
            is_demo=False,
        )
    except Exception as exc:
        # Fallback to demo mode on any LLM error
        return _demo_extract_skills(text)


@router.post("/extract-skills", response_model=AISkillExtractionOut)
async def extract_skills(
    extraction_in: AISkillExtractionIn,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Extract skills from document text. Falls back to demo mode without LLM key."""
    if settings.llm_api_key:
        return await _llm_extract_skills(extraction_in.text)
    return _demo_extract_skills(extraction_in.text)


@router.post("/extract-project-requirements", response_model=ProjectRequirementsExtractionOut)
async def extract_project_requirements(
    extraction_in: ProjectRequirementsExtractionIn,
    current_user: User = Depends(require_project_lead),
):
    """Extract project requirements from natural language description."""
    text = extraction_in.description
    text_lower = text.lower()

    # Extract required skills (demo + LLM)
    required_skills: List[str] = []
    for skill in DEMO_SKILLS:
        if skill.lower() in text_lower:
            required_skills.append(skill)

    # Estimate proficiency per skill
    required_proficiency: Dict[str, int] = {}
    for skill in required_skills:
        proficiency = 3
        for level, keywords in PROFICIENCY_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    proficiency = level
                    break
        required_proficiency[skill] = proficiency

    # Estimate headcount
    num_people = 1
    headcount_match = re.search(r"(\d+)\s*(person|people|developer|engineer|expert|analyst)", text_lower)
    if headcount_match:
        num_people = max(num_people, int(headcount_match.group(1)))

    # Estimate duration
    duration_weeks = None
    dur_match = re.search(r"(\d+)\s*(week|month)", text_lower)
    if dur_match:
        val = int(dur_match.group(1))
        if "month" in dur_match.group(0):
            val *= 4
        duration_weeks = val

    # Availability requirements
    availability_requirements = None
    if "available" in text_lower or "immediate" in text_lower:
        availability_requirements = "Immediate availability preferred"

    is_demo = not bool(settings.llm_api_key)

    if settings.llm_api_key:
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
            prompt = f"""
            Extract project requirements from this description. Return JSON with:
            required_skills (list of strings), required_proficiency (skill->1-5),
            num_people (int), duration_weeks (int), availability_requirements (string).

            Description: {text[:4000]}
            """
            resp = await client.chat.completions.create(
                model=settings.llm_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
            data = json.loads(resp.choices[0].message.content or "{}")
            return ProjectRequirementsExtractionOut(
                required_skills=data.get("required_skills", required_skills),
                required_proficiency=data.get("required_proficiency", required_proficiency),
                num_people=data.get("num_people", num_people),
                duration_weeks=data.get("duration_weeks", duration_weeks),
                availability_requirements=data.get("availability_requirements", availability_requirements),
                is_demo=False,
            )
        except Exception:
            pass

    return ProjectRequirementsExtractionOut(
        required_skills=required_skills,
        required_proficiency=required_proficiency,
        num_people=num_people,
        duration_weeks=duration_weeks,
        availability_requirements=availability_requirements,
        is_demo=True,
    )