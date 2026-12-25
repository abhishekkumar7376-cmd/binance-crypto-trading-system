from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskDecision:
    allowed: bool
    quantity: float
    notional_usdt: float
    risk_inr: float
    reason: str


def risk_budget_inr(capital_inr: float, risk_pct: float = 0.005) -> float:
    if capital_inr <= 0 or not 0 < risk_pct <= 0.005:
        raise ValueError("Capital must be positive and risk_pct must be <= 0.5%")
    return capital_inr * risk_pct


def daily_loss_limit_inr(starting_capital_inr: float, limit_pct: float = 0.01) -> float:
    if starting_capital_inr <= 0 or not 0 < limit_pct <= 0.01:
        raise ValueError("Capital must be positive and daily limit must be <= 1%")
    return starting_capital_inr * limit_pct


def size_spot_position(
    *,
    capital_inr: float,
    entry_price_usdt: float,
    stop_price_usdt: float,
    inr_per_usdt: float,
    risk_pct: float = 0.005,
    daily_realized_pnl_inr: float = 0.0,
    daily_loss_pct: float = 0.01,
    fee_rate: float = 0.001,
    slippage_rate: float = 0.001,
) -> RiskDecision:
    """Size a long-only spot position using signed daily P&L (losses are negative)."""
    if capital_inr <= 0:
        return RiskDecision(False, 0, 0, 0, "Capital must be positive")
    if entry_price_usdt <= 0 or stop_price_usdt <= 0 or inr_per_usdt <= 0:
        return RiskDecision(False, 0, 0, 0, "Prices and conversion must be positive")
    if stop_price_usdt >= entry_price_usdt:
        return RiskDecision(False, 0, 0, 0, "Spot long stop must be below entry")
    if not 0 <= fee_rate < 0.05 or not 0 <= slippage_rate < 0.05:
        return RiskDecision(False, 0, 0, 0, "Fee or slippage assumption is invalid")

    daily_limit = daily_loss_limit_inr(capital_inr, daily_loss_pct)
    if daily_realized_pnl_inr <= -daily_limit:
        return RiskDecision(False, 0, 0, 0, "Daily loss lock reached")

    # A negative realized P&L consumes the daily loss budget. Profits do not
    # increase the per-trade risk cap.
    remaining_daily_budget = max(0.0, daily_limit + min(0.0, daily_realized_pnl_inr))
    budget = min(risk_budget_inr(capital_inr, risk_pct), remaining_daily_budget)
    if budget <= 0:
        return RiskDecision(False, 0, 0, 0, "No daily risk budget remains")

    price_risk = (entry_price_usdt - stop_price_usdt) / entry_price_usdt
    total_risk_fraction = price_risk + 2 * (fee_rate + slippage_rate)
    if total_risk_fraction <= 0:
        return RiskDecision(False, 0, 0, 0, "Invalid total risk fraction")

    risk_usdt = budget / inr_per_usdt
    notional = risk_usdt / total_risk_fraction
    notional = min(notional, capital_inr / inr_per_usdt)
    quantity = notional / entry_price_usdt
    estimated_risk = notional * total_risk_fraction * inr_per_usdt
    if estimated_risk > budget + 1e-8:
        return RiskDecision(False, 0, 0, estimated_risk, "Calculated risk exceeds budget")
    return RiskDecision(True, quantity, notional, estimated_risk, "Paper sizing only")
