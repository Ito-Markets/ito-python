"""Research data endpoints: orderbook snapshots, spot klines, bulk prices."""

from __future__ import annotations

from typing import Any

from ito._http import HttpTransport


class Data:
    """Raw data access for quantitative research — orderbook L2, spot klines, bulk prices."""

    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def orderbook(
        self,
        venue: str,
        start: str,
        end: str,
        market_id: str | None = None,
        limit: int = 5000,
        offset: int = 0,
    ) -> dict[str, Any]:
        """Historical L2 orderbook snapshots (max 168h / 7-day window per request).

        Args:
            venue: One of 'polymarket', 'kalshi', 'hyperliquid'.
            start: ISO 8601 start timestamp (required).
            end: ISO 8601 end timestamp (required).
            market_id: Optional filter by market identifier (condition_id, ticker).
            limit: Max rows (default 5000, max 50000).
            offset: Pagination offset (default 0).
        """
        return self._http.get(
            "/data/orderbook",
            params={
                "venue": venue,
                "start": start,
                "end": end,
                "market_id": market_id,
                "limit": limit,
                "offset": offset,
            },
        )

    def spot_klines(
        self,
        symbol: str,
        start: str,
        end: str,
        interval: int = 300,
        limit: int = 5000,
    ) -> dict[str, Any]:
        """Historical spot OHLCV candles for major cryptoassets.

        Args:
            symbol: Asset symbol — 'BTC', 'ETH', or 'SOL'.
            start: ISO 8601 start timestamp (required).
            end: ISO 8601 end timestamp (required).
            interval: Candle interval in seconds, 60–86400 (default 300 = 5m).
            limit: Max rows (default 5000, max 50000).
        """
        return self._http.get(
            "/data/spot/klines",
            params={
                "symbol": symbol,
                "start": start,
                "end": end,
                "interval": interval,
                "limit": limit,
            },
        )

    def prices(
        self,
        market_ids: list[str],
        days: int = 30,
    ) -> dict[str, Any]:
        """Bulk daily close prices for multiple markets.

        Args:
            market_ids: List of market identifiers (max 50).
            days: Lookback window in days (default 30, max 365).
        """
        return self._http.get(
            "/data/prices",
            params={
                "market_ids": ",".join(market_ids),
                "days": days,
            },
        )
