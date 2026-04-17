from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, Company, ExecutiveChange, OutreachDraft
from app.config import settings
from app.schemas import AdminStats

router = APIRouter(prefix="/admin", tags=["admin"])


async def require_admin(x_admin_secret: str = Header(...)):
    if x_admin_secret != settings.ADMIN_SECRET:
        raise HTTPException(status_code=403, detail="Invalid admin secret")


@router.get("/stats", response_model=AdminStats, dependencies=[Depends(require_admin)])
async def admin_stats(db: AsyncSession = Depends(get_db)):
    total_users = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    total_companies = (await db.execute(select(func.count()).select_from(Company))).scalar_one()
    total_changes = (await db.execute(select(func.count()).select_from(ExecutiveChange))).scalar_one()
    total_drafts = (await db.execute(select(func.count()).select_from(OutreachDraft))).scalar_one()

    return AdminStats(
        total_users=total_users,
        total_companies=total_companies,
        total_changes=total_changes,
        total_drafts=total_drafts,
    )
