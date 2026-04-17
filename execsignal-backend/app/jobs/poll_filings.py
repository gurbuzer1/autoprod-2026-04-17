import asyncio
import logging
from datetime import date

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Company, ExecutiveChange
from app.services.edgar import fetch_submissions, fetch_filing_document
from app.services.item502_parser import parse_item502

logger = logging.getLogger(__name__)


async def poll_sec_filings():
    """Poll EDGAR for 8-K filings with Item 5.02 for all resolved companies."""
    logger.info("poll_sec_filings: starting")

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Company).where(Company.cik.isnot(None)))
        companies = result.scalars().all()

    for company in companies:
        try:
            await _process_company(company)
        except Exception as exc:
            logger.error("poll_sec_filings: error for %s: %s", company.ticker, exc)
        await asyncio.sleep(0.11)  # EDGAR rate limit

    logger.info("poll_sec_filings: done, processed %d companies", len(companies))


async def _process_company(company: Company):
    submissions = await fetch_submissions(company.cik)
    filings = submissions.get("filings", {}).get("recent", {})

    forms = filings.get("form", [])
    accessions = filings.get("accessionNumber", [])
    filing_dates = filings.get("filingDate", [])
    primary_docs = filings.get("primaryDocument", [])

    async with AsyncSessionLocal() as db:
        for form, accession, filing_date_str, primary_doc in zip(
            forms, accessions, filing_dates, primary_docs
        ):
            if form != "8-K":
                continue

            accession_nodashes = accession.replace("-", "")

            # Skip already-processed filings
            existing = await db.execute(
                select(ExecutiveChange).where(ExecutiveChange.accession_number == accession)
            )
            if existing.scalar_one_or_none():
                continue

            await asyncio.sleep(0.11)  # rate limit between doc fetches
            try:
                doc_text = await fetch_filing_document(
                    cik=company.cik,
                    accession_nodashes=accession_nodashes,
                    primary_doc=primary_doc,
                )
            except Exception as exc:
                logger.debug("poll_sec_filings: failed to fetch doc %s: %s", accession, exc)
                continue

            # Only process filings that contain Item 5.02
            if "Item 5.02" not in doc_text and "ITEM 5.02" not in doc_text:
                continue

            parsed = parse_item502(doc_text)
            if not parsed:
                logger.debug("poll_sec_filings: could not parse Item 5.02 in %s", accession)
                continue

            try:
                filing_date = date.fromisoformat(filing_date_str)
            except ValueError:
                filing_date = date.today()

            change = ExecutiveChange(
                company_id=company.id,
                executive_name=parsed["executive_name"],
                role=parsed["role"],
                change_type=parsed["change_type"],
                filing_date=filing_date,
                accession_number=accession,
                item_502_text=parsed.get("item_502_text", ""),
            )
            db.add(change)

        await db.commit()
