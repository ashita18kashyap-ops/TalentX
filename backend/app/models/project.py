"""
Project model — project intake & lifecycle.
"""
from sqlalchemy import Date, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Project(Base):
    __tablename__ = "projects"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    raw_nl_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    project_lead_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")  # draft, open, filled, closed
    start_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    duration_weeks: Mapped[int | None] = mapped_column(nullable=True)

    # Relationships
    project_lead: Mapped["Employee | None"] = relationship("Employee", foreign_keys=[project_lead_id])
    requirements: Mapped[list["ProjectRequirement"]] = relationship(
        "ProjectRequirement", back_populates="project", cascade="all, delete-orphan"
    )
    candidate_matches: Mapped[list["CandidateMatch"]] = relationship(
        "CandidateMatch", back_populates="project", cascade="all, delete-orphan"
    )
    project_assignments: Mapped[list["ProjectAssignment"]] = relationship(
        "ProjectAssignment", back_populates="project", cascade="all, delete-orphan"
    )
    skill_gap_analyses: Mapped[list["SkillGapAnalysis"]] = relationship(
        "SkillGapAnalysis", back_populates="project", cascade="all, delete-orphan"
    )
    learning_paths: Mapped[list["LearningPath"]] = relationship(
        "LearningPath", back_populates="project", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, title={self.title})>"