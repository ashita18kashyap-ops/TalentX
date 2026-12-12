"""Certificate schemas."""
from datetime import date
from typing import List, Optional
from pydantic import BaseModel


class CertificateBase(BaseModel):
    name: str
    issuing_org: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    file_url: Optional[str] = None
    skill_ids: Optional[str] = None


class CertificateCreate(CertificateBase):
    pass


class CertificateUpdate(BaseModel):
    name: Optional[str] = None
    issuing_org: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    file_url: Optional[str] = None
    skill_ids: Optional[str] = None


class CertificateOut(CertificateBase):
    id: str
    employee_id: str

    class Config:
        from_attributes = True