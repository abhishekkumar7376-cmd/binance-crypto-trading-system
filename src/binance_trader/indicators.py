from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import math


def candles_to_rows(klines: Sequence[Sequence[Any]]) -> list[dict[str, float]]:
    rows = []
    for k in klines:
        if len(k) < 8:
            continue
        rows.append({
            "open_time": float(k[0]),
            "open": float(k[1]),
            "high": float(k[2]),
            "low": float(k[3]),
            "close": float(k[4]),
            "volume": float(k[5]),
            "close_time": float(k[6]),
            "quote_volume": float(k[7]),
        })
    return rows


def ema(values: Sequence[float], period: int) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be positive")
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    seed = sum(values[:period]) / period
    out[period - 1] = seed
    alpha = 2 / (period + 1)
    current = seed
    for i in range(period, len(values)):
        current = values[i] * alpha + current * (1 - alpha)
        out[i] = current
    return out


def rsi(values: Sequence[float], period: int = 14) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if period < 1:
        raise ValueError("period must be positive")
    if len(values) <= period:
        return out
    gains = [max(values[i] - values[i - 1], 0.0) for i in range(1, len(values))]
    losses = [max(values[i - 1] - values[i], 0.0) for i in range(1, len(values))]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    def value(g: float, l: float) -> float:
        if l == 0:
            return 100.0 if g > 0 else 50.0
        rs = g / l
        return 100 - (100 / (1 + rs))

    out[period] = value(avg_gain, avg_loss)
    for i in range(period + 1, len(values)):
        avg_gain = ((period - 1) * avg_gain + gains[i - 1]) / period
        avg_loss = ((period - 1) * avg_loss + losses[i - 1]) / period
        out[i] = value(avg_gain, avg_loss)
    return out


def macd(values: Sequence[float]) -> tuple[list[float | None], list[float | None], list[float | None]]:
    fast = ema(values, 12)
    slow = ema(values, 26)
    line: list[float | None] = [
        (f - s) if f is not None and s is not None else None
        for f, s in zip(fast, slow)
    ]
    valid = [x for x in line if x is not None]
    signal_valid = ema(valid, 9)
    signal: list[float | None] = [None] * len(values)
    j = 0
    for i, x in enumerate(line):
        if x is not None:
            signal[i] = signal_valid[j]
            j += 1
    hist = [
        (m - s) if m is not None and s is not None else None
        for m, s in zip(line, signal)
    ]
    return line, signal, hist


def bollinger(values: Sequence[float], period: int = 20, deviations: float = 2.0):
    middle: list[float | None] = [None] * len(values)
    upper: list[float | None] = [None] * len(values)
    lower: list[float | None] = [None] * len(values)
    for i in range(period - 1, len(values)):
        window = values[i - period + 1 : i + 1]
        mean = sum(window) / period
        variance = sum((x - mean) ** 2 for x in window) / period
        sd = math.sqrt(variance)
        middle[i], upper[i], lower[i] = mean, mean + deviations * sd, mean - deviations * sd
    return middle, upper, lower


def rolling_vwap(rows: Sequence[dict[str, float]], period: int = 20) -> list[float | None]:
    out: list[float | None] = [None] * len(rows)
    for i in range(period - 1, len(rows)):
        window = rows[i - period + 1 : i + 1]
        volume = sum(r["volume"] for r in window)
        if volume <= 0:
            continue
        out[i] = sum(
            ((r["high"] + r["low"] + r["close"]) / 3) * r["volume"] for r in window
        ) / volume
    return out


def volume_ratio(rows: Sequence[dict[str, float]], period: int = 20) -> list[float | None]:
    volumes = [r["volume"] for r in rows]
    out: list[float | None] = [None] * len(rows)
    for i in range(period, len(rows)):
        avg = sum(volumes[i - period : i]) / period
        out[i] = volumes[i] / avg if avg else None
    return out
