"""
Placeholder admin page route (referenced by sidebar).
"""
from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/")
async def admin_dashboard():
    return {"message": "Admin dashboard — coming soon"}