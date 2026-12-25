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
    allocation_fraction: float = 1.0,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.001,
) -> dict:
    """One-position-at-a-time spot simulation; signal at close, fill at next open.

    This is a simple allocation backtest, not the stop-based INR risk engine.
    """
    if starting_quote <= 0:
        raise ValueError("starting_quote must be positive")
    if not 0 < allocation_fraction <= 1:
        raise ValueError("allocation_fraction must be in (0, 1]")
    if not 0 <= fee_rate < 0.05 or not 0 <= slippage_rate < 0.05:
        raise ValueError("Fee or slippage assumption is invalid")

    cash = starting_quote
    position = 0.0
    entry_price = 0.0
    entry_cost = 0.0
    entry_idx = -1
    trades: list[BacktestTrade] = []

    for i in range(max(0, len(candles) - 1)):
        next_open = float(candles[i + 1]["open"])
        if next_open <= 0:
            continue

        if position == 0 and entry_signal(i, candles):
            spend = cash * allocation_fraction
            fill = next_open * (1 + slippage_rate)
            qty = spend / (fill * (1 + fee_rate))
            entry_cost = qty * fill * (1 + fee_rate)
            cash -= entry_cost
            position = qty
            entry_price = fill
            entry_idx = i + 1

        elif position > 0 and exit_signal(i, candles):
            fill = next_open * (1 - slippage_rate)
            proceeds = position * fill * (1 - fee_rate)
            pnl = proceeds - entry_cost
            cash += proceeds
            trades.append(
                BacktestTrade(entry_idx, i + 1, entry_price, fill, position, pnl, "signal")
            )
            position = 0.0
            entry_price = 0.0
            entry_cost = 0.0
            entry_idx = -1

    if position > 0 and candles:
        fill = float(candles[-1]["close"]) * (1 - slippage_rate)
        proceeds = position * fill * (1 - fee_rate)
        pnl = proceeds - entry_cost
        cash += proceeds
        trades.append(
            BacktestTrade(
                entry_idx, len(candles) - 1, entry_price, fill, position, pnl, "end_of_data"
            )
        )

    return {
        "starting_quote": starting_quote,
        "ending_equity": cash,
        "return_pct": (cash / starting_quote - 1) * 100,
        "trades": [trade.__dict__ for trade in trades],
        "warning": (
            "Prototype allocation simulator: no stop execution, exchange filters, partial fills, "
            "or intrabar sequencing. It does not enforce the stop-based INR risk cap."
        ),
    }
