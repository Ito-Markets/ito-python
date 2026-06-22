"""Research data endpoints: orderbook snapshots, bulk prices."""

from __future__ import annotations

from typing import Any

from ito._http import HttpTransport


class Data:
    """Raw data access for quantitative research — orderbook L2 and bulk prices."""

    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def orderbook(
        self,
        venue: str,
        market: str,
        start: str | None = None,
        end: str | None = None,
        limit: int = 1000,
    ) -> dict[str, Any]:
        """Historical L2 orderbook snapshots (max 24h window per request).

        Args:
            venue: One of 'polymarket', 'kalshi', 'hyperliquid'.
            market: Market identifier / ticker.
            start: ISO 8601 start time (default: 1 hour ago).
            end: ISO 8601 end time (default: now).
            limit: Max rows (default 1000, max 10000).
        """
        return self._http.get(
            "/data/orderbook",
            params={
                "venue": venue,
                "market": market,
                "start": start,
                "end": end,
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
