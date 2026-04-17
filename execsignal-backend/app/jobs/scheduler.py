import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.memory import MemoryJobStore

from app.jobs.resolve_ciks import resolve_ciks
from app.jobs.poll_filings import poll_sec_filings

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler(
    jobstores={"default": MemoryJobStore()},
    timezone="UTC",
)


def start_scheduler():
    scheduler.add_job(resolve_ciks, "interval", minutes=5, id="resolve_ciks", replace_existing=True)
    scheduler.add_job(poll_sec_filings, "interval", hours=6, id="poll_sec_filings", replace_existing=True)
    scheduler.start()
    logger.info("APScheduler started: resolve_ciks every 5 min, poll_sec_filings every 6 hours")


def stop_scheduler():
    scheduler.shutdown(wait=False)
    logger.info("APScheduler stopped")
