from __future__ import annotations

from datetime import datetime, timezone

from .journal import PaperJournal
from .risk import daily_loss_limit_inr


def daily_realized_pnl_inr(journal: PaperJournal, day: str | None = None) -> float:
    day = day or datetime.now(timezone.utc).date().isoformat()
    pnl = 0.0
    for event in journal.read_all():
        if event.get("type") != "CLOSE":
            continue
        if str(event.get("recorded_at", "")).startswith(day):
            pnl += float(event.get("realized_pnl_inr", 0.0))
    return pnl


def paper_status(journal: PaperJournal, starting_capital_inr: float) -> dict:
    pnl = daily_realized_pnl_inr(journal)
    limit = daily_loss_limit_inr(starting_capital_inr)
    return {
        "mode": "PAPER_ONLY",
        "daily_realized_pnl_inr": pnl,
        "daily_loss_limit_inr": limit,
        "locked": pnl <= -limit,
        "journal_records": len(journal.read_all()),
    }
