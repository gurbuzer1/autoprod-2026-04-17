from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Security
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import User, Company, WatchlistEntry, ExecutiveChange, OutreachDraft
from app.auth import bearer_scheme, get_current_user
from app.schemas import ExecutiveChangeFeed, DraftRequest, DraftResponse
from app.services.llm import generate_draft

router = APIRouter(prefix="/changes", tags=["changes"])


@router.get("", response_model=List[ExecutiveChangeFeed])
async def list_changes(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    change_type: Optional[str] = Query(None),
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)

    # Get user's watched company IDs
    wl_result = await db.execute(
        select(WatchlistEntry.company_id).where(WatchlistEntry.user_id == user.id)
    )
    company_ids = [row[0] for row in wl_result.all()]

    if not company_ids:
        return []

    query = (
        select(ExecutiveChange, Company, OutreachDraft)
        .join(Company, ExecutiveChange.company_id == Company.id)
        .outerjoin(OutreachDraft, OutreachDraft.change_id == ExecutiveChange.id)
        .where(ExecutiveChange.company_id.in_(company_ids))
    )
    if change_type:
        query = query.where(ExecutiveChange.change_type == change_type)

    query = query.order_by(ExecutiveChange.filing_date.desc()).offset(offset).limit(limit)
    result = await db.execute(query)
    rows = result.all()

    feed = []
    for change, company, draft in rows:
        feed.append(ExecutiveChangeFeed(
            id=change.id,
            ticker=company.ticker,
            company_name=company.name,
            executive_name=change.executive_name,
            role=change.role,
            change_type=change.change_type,
            filing_date=change.filing_date,
            accession_number=change.accession_number,
            summary=change.summary,
            draft_exists=draft is not None,
        ))
    return feed


@router.post("/{change_id}/draft", response_model=DraftResponse)
async def create_or_update_draft(
    change_id: int,
    payload: DraftRequest,
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)

    # Verify the change belongs to user's watchlist
    change = await _get_change_for_user(change_id, user, db)

    # Fetch or create draft
    result = await db.execute(
        select(OutreachDraft).where(OutreachDraft.change_id == change_id)
    )
    draft = result.scalar_one_or_none()

    draft_body = await generate_draft(
        executive_name=change.executive_name,
        role=change.role,
        change_type=change.change_type,
        company_name=change.company.name or change.company.ticker,
        item_502_text=change.item_502_text or "",
        sender_name=payload.sender_name,
        product_pitch=payload.product_pitch,
    )

    if draft is None:
        draft = OutreachDraft(
            change_id=change_id,
            sender_name=payload.sender_name,
            product_pitch=payload.product_pitch,
            draft_body=draft_body,
        )
        db.add(draft)
    else:
        draft.sender_name = payload.sender_name
        draft.product_pitch = payload.product_pitch
        draft.draft_body = draft_body

    await db.commit()
    await db.refresh(draft)
    return DraftResponse.model_validate(draft)


@router.get("/{change_id}/draft", response_model=DraftResponse)
async def get_draft(
    change_id: int,
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    user = await get_current_user(credentials=credentials, db=db)
    await _get_change_for_user(change_id, user, db)  # access check

    result = await db.execute(
        select(OutreachDraft).where(OutreachDraft.change_id == change_id)
    )
    draft = result.scalar_one_or_none()
    if draft is None:
        raise HTTPException(status_code=404, detail="No draft found for this change")

    return DraftResponse.model_validate(draft)


async def _get_change_for_user(change_id: int, user: User, db: AsyncSession) -> ExecutiveChange:
    """Return the ExecutiveChange if it belongs to a company on user's watchlist."""
    wl_result = await db.execute(
        select(WatchlistEntry.company_id).where(WatchlistEntry.user_id == user.id)
    )
    company_ids = [row[0] for row in wl_result.all()]

    result = await db.execute(
        select(ExecutiveChange).where(
            ExecutiveChange.id == change_id,
            ExecutiveChange.company_id.in_(company_ids),
        )
    )
    change = result.scalar_one_or_none()
    if change is None:
        raise HTTPException(status_code=404, detail="Change not found")

    # Eagerly load company for name access
    await db.refresh(change, ["company"])
    return change
