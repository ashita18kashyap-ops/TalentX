"""
EmployeeSkill model — mapping between employees and skills with evidence.
"""
from sqlalchemy import Boolean, Float, Integer, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class EmployeeSkill(Base):
    __tablename__ = "employee_skills"

    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    skill_id: Mapped[str] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True
    )
    proficiency: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    source: Mapped[str] = mapped_column(String(50), nullable=False)  # self, ai, upload, certificate
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)  # 0-1
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by: Mapped[str | None] = mapped_column(String(255), nullable=True)
    verified_at: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="employee_skills")
    skill: Mapped["Skill"] = relationship("Skill", back_populates="employee_skills")
    evidence: Mapped[list["SkillEvidence"]] = relationship(
        "SkillEvidence", back_populates="employee_skill", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<EmployeeSkill(employee_id={self.employee_id}, skill_id={self.skill_id}, proficiency={self.proficiency})>"