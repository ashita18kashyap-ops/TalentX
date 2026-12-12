"""
EmployeeAvailability model — availability per project window.
"""
from sqlalchemy import Date, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class EmployeeAvailability(Base):
    __tablename__ = "employee_availability"

    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[str | None] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    available_from: Mapped[Date | None] = mapped_column(Date, nullable=True)
    available_to: Mapped[Date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="available")  # available, committed, on_leave

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="employee_availability")
    project: Mapped["Project | None"] = relationship("Project", foreign_keys=[project_id])

    def __repr__(self) -> str:
        return f"<EmployeeAvailability(employee_id={self.employee_id}, status={self.status})>"