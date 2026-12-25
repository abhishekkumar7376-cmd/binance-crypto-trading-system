from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _float(name: str, default: float) -> float:
    raw = os.getenv(name)
    return default if raw is None or raw.strip() == "" else float(raw)


def _int(name: str, default: int) -> int:
    raw = os.getenv(name)
    return default if raw is None or raw.strip() == "" else int(raw)


@dataclass(frozen=True)
class Settings:
    binance_base_url: str = os.getenv("BINANCE_BASE_URL", "https://api.binance.com")
    starting_capital_inr: float = _float("STARTING_CAPITAL_INR", 25_000.0)
    risk_per_trade_pct: float = _float("RISK_PER_TRADE_PCT", 0.005)
    daily_loss_limit_pct: float = _float("DAILY_LOSS_LIMIT_PCT", 0.01)
    # Zero by default: do not silently use a stale hard-coded FX conversion.
    inr_per_usdt: float = _float("INR_PER_USDT", 0.0)
    watchlist: tuple[str, ...] = tuple(
        s.strip().upper()
        for s in os.getenv(
            "WATCHLIST", "BTCUSDT,ETHUSDT,SOLUSDT,BNBUSDT,XRPUSDT"
        ).split(",")
        if s.strip()
    )
    kline_interval: str = os.getenv("KLINE_INTERVAL", "1h")
    kline_limit: int = _int("KLINE_LIMIT", 500)
    taker_fee_rate: float = _float("TAKER_FEE_RATE", 0.001)
    assumed_slippage_rate: float = _float("ASSUMED_SLIPPAGE_RATE", 0.001)
    journal_path: Path = Path(os.getenv("JOURNAL_PATH", "data/paper_journal.jsonl"))
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")

    def validate(self, *, require_fx: bool = False) -> None:
        if self.starting_capital_inr <= 0:
            raise ValueError("STARTING_CAPITAL_INR must be positive")
        if not 0 < self.risk_per_trade_pct <= 0.005:
            raise ValueError("Risk per trade cannot exceed 0.5%")
        if not 0 < self.daily_loss_limit_pct <= 0.01:
            raise ValueError("Daily loss limit cannot exceed 1%")
        if self.inr_per_usdt < 0 or (require_fx and self.inr_per_usdt <= 0):
            raise ValueError("Set a current positive INR_PER_USDT before INR risk sizing")
        if not self.watchlist:
            raise ValueError("WATCHLIST cannot be empty")
        if not 1 <= self.kline_limit <= 1000:
            raise ValueError("KLINE_LIMIT must be between 1 and 1000")
        if not 0 <= self.taker_fee_rate < 0.05:
            raise ValueError("TAKER_FEE_RATE is outside the supported range")
        if not 0 <= self.assumed_slippage_rate < 0.05:
            raise ValueError("ASSUMED_SLIPPAGE_RATE is outside the supported range")
