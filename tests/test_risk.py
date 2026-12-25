import pytest

from binance_trader.risk import (
    daily_loss_limit_inr, risk_budget_inr, size_spot_position
)


def test_default_caps_match_user_limits():
    assert risk_budget_inr(25_000) == pytest.approx(125)
    assert daily_loss_limit_inr(25_000) == pytest.approx(250)


def test_cannot_configure_risk_above_half_percent():
    with pytest.raises(ValueError):
        risk_budget_inr(25_000, 0.006)


def test_cannot_configure_daily_loss_above_one_percent():
    with pytest.raises(ValueError):
        daily_loss_limit_inr(25_000, 0.011)


def test_daily_lock_blocks_new_position_at_limit():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86, daily_realized_pnl_inr=-250,
    )
    assert not decision.allowed
    assert "lock" in decision.reason.lower()


def test_partial_daily_loss_reduces_remaining_risk_budget():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86, daily_realized_pnl_inr=-200,
    )
    assert decision.allowed
    assert decision.risk_inr <= 50


def test_positive_daily_pnl_does_not_increase_trade_risk_cap():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86, daily_realized_pnl_inr=500,
    )
    assert decision.allowed
    assert decision.risk_inr <= 125


def test_position_risk_is_capped():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86,
    )
    assert decision.allowed
    assert decision.risk_inr <= 125
