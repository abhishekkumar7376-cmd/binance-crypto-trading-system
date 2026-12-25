from binance_trader.indicators import ema, rsi


def test_ema_seeds_after_period():
    result = ema([1, 2, 3, 4, 5], 3)
    assert result[:2] == [None, None]
    assert result[2] == 2
    assert result[3] is not None


def test_rsi_flat_market_is_neutral():
    result = rsi([10.0] * 20, 14)
    assert result[14] == 50
