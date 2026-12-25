from binance_trader.backtest import run_long_only_backtest


def candle(open_price, close_price):
    return {"open": open_price, "close": close_price}


def test_backtest_accounts_for_multiple_closed_trades():
    candles = [
        candle(100, 100),
        candle(100, 110),
        candle(110, 110),
        candle(110, 121),
        candle(121, 121),
    ]
    result = run_long_only_backtest(
        candles,
        entry_signal=lambda i, _: i in (0, 2),
        exit_signal=lambda i, _: i in (1, 3),
        starting_quote=1000,
        fee_rate=0,
        slippage_rate=0,
    )
    assert len(result["trades"]) == 2
    assert result["trades"][0]["pnl_quote"] == 100
    assert result["trades"][1]["pnl_quote"] == 110
    assert result["ending_equity"] == 1210
