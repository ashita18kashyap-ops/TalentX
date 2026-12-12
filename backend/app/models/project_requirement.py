"""
ProjectRequirement model — AI-extracted required skills for a project.
"""
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ProjectRequirement(Base):
    __tablename__ = "project_requirements"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    required_proficiency: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    min_people: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_critical: Mapped[bool] = mapped_column(default=False, nullable=False)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="requirements")
    skill: Mapped["Skill"] = relationship("Skill", back_populates="project_requirements")

    def __repr__(self) -> str:
        return f"<ProjectRequirement(project_id={self.project_id}, skill_id={self.skill_id})>"