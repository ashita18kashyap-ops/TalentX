"""
SkillEvidence model — supporting evidence for each skill claim.
"""
from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class SkillEvidence(Base):
    __tablename__ = "skill_evidence"

    employee_skill_id: Mapped[str] = mapped_column(
        ForeignKey("employee_skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evidence_type: Mapped[str] = mapped_column(String(50), nullable=False)  # project, certificate, upload, self
    description: Mapped[str] = mapped_column(Text, nullable=False)
    source_document: Mapped[str | None] = mapped_column(String(255), nullable=True)
    project_id: Mapped[str | None] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    date: Mapped[str | None] = mapped_column(String(50), nullable=True)
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    employee_skill: Mapped["EmployeeSkill"] = relationship(
        "EmployeeSkill", back_populates="evidence"
    )
    project: Mapped["Project | None"] = relationship("Project", foreign_keys=[project_id])

    def __repr__(self) -> str:
        return f"<SkillEvidence(id={self.id}, type={self.evidence_type})>"