import json

from binance_trader.journal import PaperJournal
from binance_trader.paper import daily_realized_pnl_inr


def test_daily_pnl_uses_india_local_calendar_date(tmp_path):
    path = tmp_path / "journal.jsonl"
    path.write_text(
        json.dumps({
            "type": "CLOSE",
            "recorded_at": "2026-12-24T20:00:00+00:00",
            "realized_pnl_inr": -75,
        }) + "\\n",
        encoding="utf-8",
    )
    journal = PaperJournal(path)
    # 20:00 UTC on Dec 24 is 01:30 on Dec 25 in India.
    assert daily_realized_pnl_inr(journal, "2026-12-25") == -75
    assert daily_realized_pnl_inr(journal, "2026-12-24") == 0
