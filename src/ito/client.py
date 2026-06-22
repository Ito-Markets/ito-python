"""Main client — entry point for all Ito API interactions."""

from __future__ import annotations

from ito._http import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, MAX_RETRIES, HttpTransport
from ito.resources.backtests import Backtests
from ito.resources.baskets import Baskets
from ito.resources.data import Data
from ito.resources.markets import Markets


class ItoClient:
    """Ito Markets API client.

    Usage::

        from ito import ItoClient

        client = ItoClient("ito_...")

        # Baskets
        baskets = client.baskets.list()
        price = client.baskets.price("ai-frontier")
        history = client.baskets.history("ai-frontier")

        # Markets
        markets = client.markets.search(category="crypto")
        market = client.markets.get("will-x-happen")
        prices = client.markets.history("will-x-happen", days=90)

        # Research data
        orderbook = client.data.orderbook(
            venue="polymarket",
            start="2026-06-01T00:00:00Z",
            end="2026-06-01T01:00:00Z",
            market_id="will-x-happen",
        )
        bulk_prices = client.data.prices(["market-a", "market-b"], days=30)

        # Backtesting
        strategies = client.backtests.strategies()
        result = client.backtests.run(
            strategy_id="wsc_crypto_updown_delta_hedged_roll",
            dataset_id="clickhouse:ito_hot.platform_orderbook_l2",
            venues=["polymarket"],
            date_range={"start": "2026-05-01T00:00:00Z", "end": "2026-05-02T00:00:00Z"},
            basket_id="middle-east-conflict",  # restrict to thematic basket
        )

    Args:
        api_key: Your Ito API key (starts with 'ito_').
        base_url: API base URL (default: https://itomarkets.com/api/v1).
        timeout: Request timeout in seconds (default: 30).
        max_retries: Max retry attempts for transient errors (default: 3).
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ) -> None:
        self._http = HttpTransport(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )
        self.baskets = Baskets(self._http)
        self.markets = Markets(self._http)
        self.data = Data(self._http)
        self.backtests = Backtests(self._http)

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._http.close()

    def __enter__(self) -> "ItoClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"ItoClient(base_url={self._http._base_url!r})"
