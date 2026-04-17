import logging
from typing import Any, Dict

import httpx
from app.config import settings

logger = logging.getLogger(__name__)

_HEADERS = {"User-Agent": settings.SEC_USER_AGENT}

# Two separate clients per EDGAR docs recommendation
www_sec_client = httpx.AsyncClient(
    base_url="https://www.sec.gov",
    headers=_HEADERS,
    timeout=30.0,
)

data_sec_client = httpx.AsyncClient(
    base_url="https://data.sec.gov",
    headers=_HEADERS,
    timeout=30.0,
)


async def fetch_company_tickers() -> Dict[str, Any]:
    """
    Fetch https://www.sec.gov/files/company_tickers.json
    Returns a dict keyed by UPPER-CASE ticker -> {"cik": str, "name": str}
    """
    response = await www_sec_client.get("/files/company_tickers.json")
    response.raise_for_status()
    raw: Dict[str, Any] = response.json()

    # Raw format: {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}, ...}
    ticker_map: Dict[str, Any] = {}
    for entry in raw.values():
        ticker = entry.get("ticker", "").upper()
        if ticker:
            ticker_map[ticker] = {
                "cik": str(entry["cik_str"]).zfill(10),
                "name": entry.get("title", ""),
            }
    return ticker_map


async def fetch_submissions(cik: str) -> Dict[str, Any]:
    """
    Fetch https://data.sec.gov/submissions/CIK{zero_padded_10}.json
    cik should already be zero-padded to 10 digits.
    """
    path = f"/submissions/CIK{cik.zfill(10)}.json"
    response = await data_sec_client.get(path)
    response.raise_for_status()
    return response.json()


async def fetch_filing_document(cik: str, accession_nodashes: str, primary_doc: str) -> str:
    """
    Fetch the primary document of a filing.
    URL: https://www.sec.gov/Archives/edgar/data/{cik}/{accession_nodashes}/{primaryDoc}
    Returns the document text (HTML or plain text).
    """
    # Strip leading zeros from CIK for the Archives path
    cik_stripped = str(int(cik))
    path = f"/Archives/edgar/data/{cik_stripped}/{accession_nodashes}/{primary_doc}"
    response = await www_sec_client.get(path)
    response.raise_for_status()
    return response.text
