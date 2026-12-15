"""Standalone Redis-coordinated background sweep worker for SMS-BMC."""

import asyncio
import logging
from datetime import date, datetime, timedelta, timezone

import redis.asyncio as aioredis
from sqlalchemy import select, update

from app.core.config import get_settings
from app.core.database import AsyncSessionLocal
from app.models.attendance import AttendanceSession
from app.models.comms import Announcement
from app.models.finance import Invoice, Payment, PaymentAllocation
from app.services.domain_service import compute_invoice_financials

logging.basicConfig(level=logging.INFO, format="%(asctime)s [worker] %(levelname)s %(message)s")
logger = logging.getLogger("sms_worker")
settings = get_settings()


async def run_sweep_once() -> None:
    async with AsyncSessionLocal() as db:
        now = datetime.now(timezone.utc)
        cutoff_date = date.today() - timedelta(days=2)

        # 1. Lock submitted attendance sessions past the 2-day edit window (BR-ATT-004)
        res = await db.execute(
            update(AttendanceSession)
            .where(AttendanceSession.status == "SUBMITTED", AttendanceSession.session_date < cutoff_date)
            .values(status="LOCKED", locked_at=now)
        )
        if res.rowcount:
            logger.info("Locked %d attendance sessions past edit window", res.rowcount)

        # 2. Publish scheduled announcements whose publish_at has passed
        ann_res = await db.execute(
            update(Announcement)
            .where(Announcement.status == "SCHEDULED", Announcement.publish_at <= now)
            .values(status="PUBLISHED")
        )
        if ann_res.rowcount:
            logger.info("Published %d scheduled announcements", ann_res.rowcount)

        # 3. Daily financial reconciliation check (NFR-INT-007)
        invs = (await db.execute(select(Invoice).where(Invoice.status.in_(["ISSUED", "PARTIALLY_PAID", "PAID"])))).scalars().all()
        discrepancies = 0
        for inv in invs:
            fin = await compute_invoice_financials(db, inv)
            if fin["amount_paid"] > fin["amount_due"]:
                discrepancies += 1
        if discrepancies:
            logger.warning("Reconciliation detected %d invoice over-allocations!", discrepancies)

        await db.commit()


async def main() -> None:
    logger.info("Starting SMS-BMC background sweep worker")
    while True:
        acquired = True
        r = None
        try:
            r = aioredis.from_url(settings.REDIS_URL, socket_connect_timeout=2)
            acquired = bool(await r.set("sms_bmc:worker_lock", "1", nx=True, ex=55))
        except Exception:
            acquired = True  # In-process fallback if Redis is temporarily unavailable
        finally:
            if r:
                await r.aclose()

        if acquired:
            try:
                await run_sweep_once()
            except Exception as exc:
                logger.exception("Sweep cycle failed: %s", exc)

        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
