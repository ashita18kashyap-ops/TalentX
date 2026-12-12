"""
SkillGapAnalysis model — TRAIN / MOVE / HIRE recommendations per skill gap.
"""
from sqlalchemy import Boolean, Float, Integer, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analysis"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    required_skill: Mapped[str] = mapped_column(String(255), nullable=False)
    available_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    gap_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    recommendation: Mapped[str] = mapped_column(String(50), nullable=False)  # train, move, hire
    justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_cost: Mapped[float | None] = mapped_column(nullable=True)
    estimated_duration: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_illustrative: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="skill_gap_analyses")

    def __repr__(self) -> str:
        return f"<SkillGapAnalysis(project_id={self.project_id}, skill={self.required_skill}, rec={self.recommendation})>"