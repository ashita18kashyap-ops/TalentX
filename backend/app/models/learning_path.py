"""
LearningPath model — TRAIN recommendation details.
"""
from sqlalchemy import Integer, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class LearningPath(Base):
    __tablename__ = "learning_paths"

    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    missing_skill: Mapped[str] = mapped_column(String(255), nullable=False)
    recommended_course: Mapped[str | None] = mapped_column(String(255), nullable=True)
    estimated_weeks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estimated_cost: Mapped[float | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="proposed")  # proposed, in_progress, completed

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="learning_paths")
    project: Mapped["Project | None"] = relationship("Project", back_populates="learning_paths")

    def __repr__(self) -> str:
        return f"<LearningPath(employee_id={self.employee_id}, skill={self.missing_skill})>"