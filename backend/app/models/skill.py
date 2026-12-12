"""
Skill model — canonical skill registry.
"""
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Skill(Base):
    __tablename__ = "skills"

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    employee_skills: Mapped[list["EmployeeSkill"]] = relationship(
        "EmployeeSkill", back_populates="skill", cascade="all, delete-orphan"
    )
    project_requirements: Mapped[list["ProjectRequirement"]] = relationship(
        "ProjectRequirement", back_populates="skill", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Skill(id={self.id}, name={self.name})>"