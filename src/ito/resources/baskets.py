"""Basket endpoints: catalog, pricing, history, analytics."""

from __future__ import annotations

from typing import Any

from ito._http import HttpTransport


class Baskets:
    """Access prediction market basket data — NAV pricing, history, composition."""

    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def list(self, page: int = 1, per_page: int = 20) -> dict[str, Any]:
        """List all baskets with current price and 24h change."""
        return self._http.get("/baskets", params={"page": page, "per_page": per_page})

    def get(self, basket_id: str) -> dict[str, Any]:
        """Get details and composition stats for one basket."""
        return self._http.get(f"/baskets/{basket_id}")

    def price(self, basket_id: str) -> dict[str, Any]:
        """Current price plus the latest per-underlyer snapshot."""
        return self._http.get(f"/baskets/{basket_id}/price")

    def history(self, basket_id: str, hours: int | None = None) -> dict[str, Any]:
        """Time-ordered price series for charting."""
        return self._http.get(f"/baskets/{basket_id}/history", params={"hours": hours})

    def chart(self, basket_id: str, period: str = "1d") -> dict[str, Any]:
        """Aggregated chart data for a period (1d, 1w, 1m, 3m, 6m, ytd, 1y, all)."""
        return self._http.get(f"/baskets/{basket_id}/chart", params={"period": period})

    def metrics(self, basket_id: str) -> dict[str, Any]:
        """Period returns, intraday change, and 30d volatility."""
        return self._http.get(f"/baskets/{basket_id}/metrics")

    def underlyers(
        self, basket_id: str, as_of: str | None = None, fast: bool = False
    ) -> dict[str, Any]:
        """Component market prices, weights, and stats."""
        return self._http.get(
            f"/baskets/{basket_id}/underlyers",
            params={"as_of": as_of, "fast": 1 if fast else None},
        )

    def overrides(
        self,
        basket_name: str | None = None,
        platform: str | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> dict[str, Any]:
        """Manual price/composition overrides currently applied."""
        return self._http.get(
            "/baskets/overrides",
            params={
                "basket_name": basket_name,
                "platform": platform,
                "page": page,
                "per_page": per_page,
            },
        )

    def volume_daily(self, days: int = 30, basket_id: str | None = None) -> dict[str, Any]:
        """Total traded volume aggregated by UTC day."""
        return self._http.get(
            "/baskets/volume/daily",
            params={"days": days, "basketId": basket_id},
        )
