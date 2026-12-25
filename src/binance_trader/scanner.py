from __future__ import annotations

from typing import Any

from .indicators import (
    bollinger, candles_to_rows, ema, macd, rolling_vwap, rsi, volume_ratio
)


def analyze_order_book(book: dict[str, Any], depth: int = 20) -> dict[str, float | None]:
    bids = book.get("bids", [])[:depth]
    asks = book.get("asks", [])[:depth]
    bid_notional = sum(float(price) * float(qty) for price, qty in bids)
    ask_notional = sum(float(price) * float(qty) for price, qty in asks)
    best_bid = float(bids[0][0]) if bids else 0.0
    best_ask = float(asks[0][0]) if asks else 0.0
    total = bid_notional + ask_notional
    mid = (best_bid + best_ask) / 2 if best_bid and best_ask else 0.0
    return {
        "order_book_imbalance20": (
            (bid_notional - ask_notional) / total if total > 0 else None
        ),
        "spread_bps": (
            ((best_ask - best_bid) / mid) * 10_000 if mid > 0 else None
        ),
    }


def analyze_symbol(symbol: str, klines: list[list[Any]]) -> dict[str, Any]:
    rows = candles_to_rows(klines)
    if len(rows) < 60:
        return {"symbol": symbol, "status": "INSUFFICIENT_DATA", "candles": len(rows)}
    close = [r["close"] for r in rows]
    e9, e20, e50, e200 = (ema(close, p) for p in (9, 20, 50, 200))
    rs = rsi(close)
    m_line, m_signal, m_hist = macd(close)
    bb_mid, bb_up, bb_low = bollinger(close)
    vwap = rolling_vwap(rows)
    vol_ratio = volume_ratio(rows)
    i = len(rows) - 1
    last = rows[i]
    recent = rows[-21:-1]
    prior_high = max(r["high"] for r in recent)
    prior_low = min(r["low"] for r in recent)
    breakout = last["close"] > prior_high
    breakdown = last["close"] < prior_low
    liquidity_sweep_high = last["high"] > prior_high and last["close"] < prior_high
    liquidity_sweep_low = last["low"] < prior_low and last["close"] > prior_low

    # Previous candle cleared a 20-candle resistance; current candle revisits
    # that level and closes back above it. This is a context flag, not an entry.
    base_high = max(r["high"] for r in rows[-22:-2])
    retest_up = (
        rows[-2]["close"] > base_high
        and last["low"] <= base_high * 1.002
        and last["close"] > base_high
    )

    trend_bull = bool(e9[i] and e20[i] and e50[i] and close[i] > e9[i] > e20[i] > e50[i])
    trend_bear = bool(e9[i] and e20[i] and e50[i] and close[i] < e9[i] < e20[i] < e50[i])
    macd_bull = bool(m_line[i] is not None and m_signal[i] is not None and m_line[i] > m_signal[i])
    vwap_bull = bool(vwap[i] is not None and close[i] > vwap[i])
    vol = vol_ratio[i]
    score = sum((trend_bull, macd_bull, vwap_bull, bool(vol and vol >= 1.5), breakout, retest_up))
    return {
        "symbol": symbol,
        "status": "OK",
        "close": close[i],
        "ema9": e9[i], "ema20": e20[i], "ema50": e50[i], "ema200": e200[i],
        "rsi14": rs[i],
        "macd": m_line[i], "macd_signal": m_signal[i], "macd_hist": m_hist[i],
        "bb_middle": bb_mid[i], "bb_upper": bb_up[i], "bb_lower": bb_low[i],
        "rolling_vwap20": vwap[i], "volume_ratio20": vol,
        "trend_bull": trend_bull, "trend_bear": trend_bear,
        "breakout_20": breakout, "breakdown_20": breakdown, "retest_up": retest_up,
        "liquidity_sweep_high": liquidity_sweep_high,
        "liquidity_sweep_low": liquidity_sweep_low,
        "setup_score_0_6": score,
        "signal": "WATCH_LONG" if score >= 4 else "NO_SETUP",
        "note": "Descriptive filter only; not a validated probability or trade instruction.",
    }


def scan_watchlist(client, watchlist: tuple[str, ...], interval: str, limit: int):
    results = []
    for symbol in watchlist:
        klines = client.klines(symbol, interval=interval, limit=limit)
        analysis = analyze_symbol(symbol, klines)
        if analysis["status"] == "OK":
            analysis.update(analyze_order_book(client.order_book(symbol, limit=100)))
        results.append(analysis)
    return sorted(results, key=lambda x: x.get("setup_score_0_6", -1), reverse=True)
