"""Profile correction request schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class ProfileCorrectionRequestBase(BaseModel):
    field_name: str
    current_value: Optional[str] = None
    proposed_value: Optional[str] = None
    reason: Optional[str] = None


class ProfileCorrectionRequestCreate(ProfileCorrectionRequestBase):
    pass


class ProfileCorrectionRequestUpdate(BaseModel):
    status: str  # pending, approved, rejected
    reviewed_by: Optional[str] = None


class ProfileCorrectionRequestOut(ProfileCorrectionRequestBase):
    id: str
    employee_id: str
    status: str
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True