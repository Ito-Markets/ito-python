"""Market endpoints: search, detail, price history."""

from __future__ import annotations

from typing import Any

from ito._http import HttpTransport


class Markets:
    """Search, discover, and analyze individual prediction markets."""

    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def search(
        self,
        platform: str | None = None,
        category: str | None = None,
        expiration: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """Filtered listing of open markets sorted by volume."""
        return self._http.get(
            "/markets/search",
            params={
                "platform": platform,
                "category": category,
                "expiration": expiration,
                "limit": limit,
            },
        )

    def get(self, market_id: str, platform: str | None = None) -> dict[str, Any]:
        """Full metadata for a single market."""
        return self._http.get(f"/markets/{market_id}", params={"platform": platform})

    def history(
        self, market_id: str, days: int = 90, platform: str | None = None
    ) -> dict[str, Any]:
        """Daily close price time series for a single market."""
        return self._http.get(
            f"/markets/{market_id}/history",
            params={"days": days, "platform": platform},
        )
