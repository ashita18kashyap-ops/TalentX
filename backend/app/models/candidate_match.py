"""
CandidateMatch model — explainable matching results for a project.
"""
from sqlalchemy import Boolean, Float, Integer, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class CandidateMatch(Base):
    __tablename__ = "candidate_matches"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    skill_compat: Mapped[float] = mapped_column(Float, nullable=False)  # 40% component
    evidence_strength: Mapped[float] = mapped_column(Float, nullable=False)  # 25% component
    availability_score: Mapped[float] = mapped_column(Float, nullable=False)  # 20% component
    project_exp_score: Mapped[float] = mapped_column(Float, nullable=False)  # 15% component
    matching_skills: Mapped[str | None] = mapped_column(JSON, nullable=True)  # list of skill names
    missing_skills: Mapped[str | None] = mapped_column(JSON, nullable=True)  # list of skill names
    evidence_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_hidden_talent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="candidate_matches")
    employee: Mapped["Employee"] = relationship("Employee", back_populates="candidate_matches")

    def __repr__(self) -> str:
        return f"<CandidateMatch(project_id={self.project_id}, employee_id={self.employee_id}, score={self.match_score})>"