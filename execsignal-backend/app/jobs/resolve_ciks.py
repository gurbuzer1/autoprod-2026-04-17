import logging
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Company, WatchlistEntry
from app.services.edgar import fetch_company_tickers

logger = logging.getLogger(__name__)


async def resolve_ciks():
    """Fetch SEC company_tickers.json and resolve CIKs for pending watchlist companies."""
    logger.info("resolve_ciks: starting")
    try:
        ticker_map = await fetch_company_tickers()  # {ticker_upper: {"cik": "...", "name": "..."}}
    except Exception as exc:
        logger.error("resolve_ciks: failed to fetch ticker map: %s", exc)
        return

    async with AsyncSessionLocal() as db:
        # Find companies that still need a CIK
        result = await db.execute(select(Company).where(Company.cik.is_(None)))
        companies = result.scalars().all()

        resolved = 0
        for company in companies:
            ticker_upper = company.ticker.upper()
            if ticker_upper in ticker_map:
                info = ticker_map[ticker_upper]
                company.cik = str(info["cik"]).zfill(10)
                company.name = company.name or info.get("name")
                resolved += 1

                # Update all watchlist entries for this company to "resolved"
                we_result = await db.execute(
                    select(WatchlistEntry).where(WatchlistEntry.company_id == company.id)
                )
                for entry in we_result.scalars().all():
                    entry.cik_status = "resolved"
            else:
                # Mark as unresolvable after repeated attempts could be added later
                logger.debug("resolve_ciks: no CIK found for ticker %s", company.ticker)

        await db.commit()
        logger.info("resolve_ciks: resolved %d / %d pending companies", resolved, len(companies))
