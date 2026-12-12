"""
Employee model — workforce master data.
"""
from sqlalchemy import Boolean, Date, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Employee(Base):
    __tablename__ = "employees"

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    employee_code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    hire_date: Mapped[Date] = mapped_column(Date, nullable=False)
    manager_id: Mapped[str | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True
    )
    location: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    availability_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Protected attributes are intentionally NOT stored: no gender, age, religion, caste, disability.

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="employee")
    employee_skills: Mapped[list["EmployeeSkill"]] = relationship(
        "EmployeeSkill", back_populates="employee", cascade="all, delete-orphan"
    )
    certificates: Mapped[list["Certificate"]] = relationship(
        "Certificate", back_populates="employee", cascade="all, delete-orphan"
    )
    employee_availability: Mapped[list["EmployeeAvailability"]] = relationship(
        "EmployeeAvailability", back_populates="employee", cascade="all, delete-orphan"
    )
    candidate_matches: Mapped[list["CandidateMatch"]] = relationship(
        "CandidateMatch", back_populates="employee", cascade="all, delete-orphan"
    )
    project_assignments: Mapped[list["ProjectAssignment"]] = relationship(
        "ProjectAssignment", back_populates="employee", cascade="all, delete-orphan"
    )
    learning_paths: Mapped[list["LearningPath"]] = relationship(
        "LearningPath", back_populates="employee", cascade="all, delete-orphan"
    )
    profile_correction_requests: Mapped[list["ProfileCorrectionRequest"]] = relationship(
        "ProfileCorrectionRequest", back_populates="employee", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, code={self.employee_code}, name={self.full_name})>"