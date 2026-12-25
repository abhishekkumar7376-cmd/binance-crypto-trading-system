from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence


@dataclass
class BacktestTrade:
    entry_index: int
    exit_index: int
    entry: float
    exit: float
    quantity: float
    pnl_quote: float
    reason: str


def run_long_only_backtest(
    candles: Sequence[dict[str, float]],
    entry_signal: Callable[[int, Sequence[dict[str, float]]], bool],
    exit_signal: Callable[[int, Sequence[dict[str, float]]], bool],
    *,
    starting_quote: float = 1000.0,
    risk_fraction: float = 0.005,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.001,
) -> dict:
    """Simple one-position-at-a-time simulator; signals evaluated at close, fills next open."""
    if starting_quote <= 0 or not 0 < risk_fraction <= 0.005:
        raise ValueError("Invalid capital or risk fraction")
    cash = starting_quote
    position = 0.0
    entry_price = 0.0
    entry_idx = -1
    trades: list[BacktestTrade] = []
    for i in range(len(candles) - 1):
        next_open = candles[i + 1]["open"]
        if position == 0 and entry_signal(i, candles):
            spend = cash
            fill = next_open * (1 + slippage_rate)
            qty = spend / (fill * (1 + fee_rate))
            position = qty
            cash = 0.0
            entry_price = fill
            entry_idx = i + 1
        elif position > 0 and exit_signal(i, candles):
            fill = next_open * (1 - slippage_rate)
            gross = position * fill
            fee = gross * fee_rate
            cash = gross - fee
            pnl = cash - starting_quote if not trades else cash - 0
            trades.append(BacktestTrade(entry_idx, i + 1, entry_price, fill, position, pnl, "signal"))
            position = 0.0
            entry_price = 0.0
            entry_idx = -1
    if position > 0:
        fill = candles[-1]["close"] * (1 - slippage_rate)
        cash = position * fill * (1 - fee_rate)
        trades.append(BacktestTrade(entry_idx, len(candles) - 1, entry_price, fill, position,
                                    cash - starting_quote, "end_of_data"))
    equity = cash + position * (candles[-1]["close"] if candles else 0.0)
    return {
        "starting_quote": starting_quote,
        "ending_equity": equity,
        "return_pct": (equity / starting_quote - 1) * 100,
        "trades": [trade.__dict__ for trade in trades],
        "warning": "Prototype simulator: validate accounting, stop handling, and intrabar assumptions before interpreting results.",
    }
