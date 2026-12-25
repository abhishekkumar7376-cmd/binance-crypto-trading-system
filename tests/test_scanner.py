from binance_trader.scanner import analyze_order_book


def test_order_book_imbalance_and_spread():
    result = analyze_order_book({
        "bids": [["99", "2"], ["98", "1"]],
        "asks": [["101", "1"], ["102", "1"]],
    })
    assert result["order_book_imbalance20"] > 0
    assert result["spread_bps"] > 0
