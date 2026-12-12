"""
Certificate model.
"""
from sqlalchemy import Date, String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Certificate(Base):
    __tablename__ = "certificates"

    employee_id: Mapped[str] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    issuing_org: Mapped[str | None] = mapped_column(String(255), nullable=True)
    issue_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    skill_ids: Mapped[str | None] = mapped_column(String(500), nullable=True)  # comma-separated skill IDs

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="certificates")

    def __repr__(self) -> str:
        return f"<Certificate(id={self.id}, name={self.name})>"