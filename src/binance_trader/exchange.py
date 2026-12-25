from __future__ import annotations

import time
from typing import Any

import requests


class BinancePublicClient:
    """Public market-data client. Intentionally has no authenticated order methods."""

    def __init__(self, base_url: str = "https://api.binance.com", timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "binance-crypto-trading-system/0.1"})

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                response = self.session.get(url, params=params, timeout=self.timeout)
                response.raise_for_status()
                payload = response.json()
                if isinstance(payload, dict) and "code" in payload and payload["code"] < 0:
                    raise RuntimeError(f"Binance API error: {payload}")
                return payload
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
                if attempt < 2:
                    time.sleep(0.4 * (2**attempt))
        raise RuntimeError(f"Binance request failed: {last_error}") from last_error

    def exchange_info(self, symbol: str | None = None) -> dict[str, Any]:
        params = {"symbol": symbol.upper()} if symbol else None
        return self._get("/api/v3/exchangeInfo", params)

    def klines(self, symbol: str, interval: str = "1h", limit: int = 500) -> list[list[Any]]:
        if not 1 <= limit <= 1000:
            raise ValueError("Binance kline limit must be between 1 and 1000")
        return self._get(
            "/api/v3/klines",
            {"symbol": symbol.upper(), "interval": interval, "limit": limit},
        )

    def ticker_24h(self, symbol: str | None = None) -> Any:
        params = {"symbol": symbol.upper()} if symbol else None
        return self._get("/api/v3/ticker/24hr", params)

    def order_book(self, symbol: str, limit: int = 100) -> dict[str, Any]:
        if limit not in {5, 10, 20, 50, 100, 500, 1000, 5000}:
            raise ValueError("Unsupported Binance depth limit")
        return self._get("/api/v3/depth", {"symbol": symbol.upper(), "limit": limit})
