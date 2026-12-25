from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from .journal import PaperJournal
from .risk import daily_loss_limit_inr

INDIA_TZ = ZoneInfo("Asia/Kolkata")


def daily_realized_pnl_inr(journal: PaperJournal, day: str | None = None) -> float:
    """Sum paper closes by India-local calendar date; journal timestamps are UTC."""
    day = day or datetime.now(INDIA_TZ).date().isoformat()
    pnl = 0.0
    for event in journal.read_all():
        if event.get("type") != "CLOSE":
            continue
        timestamp = event.get("recorded_at")
        if not timestamp:
            continue
        try:
            recorded = datetime.fromisoformat(str(timestamp).replace("Z", "+00:00"))
            if recorded.tzinfo is None:
                recorded = recorded.replace(tzinfo=ZoneInfo("UTC"))
            if recorded.astimezone(INDIA_TZ).date().isoformat() == day:
                pnl += float(event.get("realized_pnl_inr", 0.0))
        except (ValueError, TypeError):
            continue
    return pnl


def paper_status(journal: PaperJournal, starting_capital_inr: float) -> dict:
    pnl = daily_realized_pnl_inr(journal)
    limit = daily_loss_limit_inr(starting_capital_inr)
    return {
        "mode": "PAPER_ONLY",
        "timezone": "Asia/Kolkata",
        "daily_realized_pnl_inr": pnl,
        "daily_loss_limit_inr": limit,
        "locked": pnl <= -limit,
        "journal_records": len(journal.read_all()),
    }
