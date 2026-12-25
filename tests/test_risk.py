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


def test_daily_lock_blocks_new_position():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86, daily_realized_loss_inr=-250,
    )
    assert not decision.allowed
    assert "lock" in decision.reason.lower()


def test_position_risk_is_capped():
    decision = size_spot_position(
        capital_inr=25_000, entry_price_usdt=100, stop_price_usdt=98,
        inr_per_usdt=86,
    )
    assert decision.allowed
    assert decision.risk_inr <= 125
