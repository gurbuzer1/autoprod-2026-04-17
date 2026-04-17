from typing import List

from fastapi import APIRouter, Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, Company, WatchlistEntry
from app.auth import bearer_scheme, get_current_user
from app.schemas import WatchlistEntry as WatchlistEntrySchema, WatchlistAddRequest, WatchlistAddResponse

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


def _auth_dep(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    return credentials, db


async def _resolve_user(credentials, db) -> User:
    return await get_current_user(credentials=credentials, db=db)


@router.get("", response_model=List[WatchlistEntrySchema])
async def get_watchlist(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)

    result = await db.execute(
        select(WatchlistEntry, Company)
        .join(Company, WatchlistEntry.company_id == Company.id)
        .where(WatchlistEntry.user_id == user.id)
    )
    rows = result.all()

    entries = []
    for we, company in rows:
        entries.append(WatchlistEntrySchema(
            ticker=company.ticker,
            name=company.name,
            cik=company.cik,
            cik_status=we.cik_status,
            added_at=we.added_at,
        ))
    return entries


@router.post("", response_model=WatchlistAddResponse, status_code=status.HTTP_201_CREATED)
async def add_to_watchlist(
    payload: WatchlistAddRequest,
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)
    ticker = payload.ticker.upper().strip()

    # Get or create company
    result = await db.execute(select(Company).where(Company.ticker == ticker))
    company = result.scalar_one_or_none()
    if company is None:
        company = Company(ticker=ticker)
        db.add(company)
        await db.flush()

    # Check existing entry
    existing = await db.execute(
        select(WatchlistEntry)
        .where(WatchlistEntry.user_id == user.id, WatchlistEntry.company_id == company.id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Ticker already in watchlist")

    entry = WatchlistEntry(user_id=user.id, company_id=company.id, cik_status="pending")
    db.add(entry)
    await db.commit()

    return WatchlistAddResponse(ticker=ticker, cik_status="pending")


@router.delete("/{ticker}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_watchlist(
    ticker: str,
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)
    ticker = ticker.upper().strip()

    result = await db.execute(select(Company).where(Company.ticker == ticker))
    company = result.scalar_one_or_none()
    if company is None:
        raise HTTPException(status_code=404, detail="Ticker not found")

    result2 = await db.execute(
        select(WatchlistEntry)
        .where(WatchlistEntry.user_id == user.id, WatchlistEntry.company_id == company.id)
    )
    entry = result2.scalar_one_or_none()
    if entry is None:
        raise HTTPException(status_code=404, detail="Ticker not in your watchlist")

    await db.delete(entry)
    await db.commit()
