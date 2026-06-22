"""Tests for the Ito SDK client — validates request construction and error handling."""

from __future__ import annotations

import json

import pytest
import httpx
import respx

from ito import (
    ItoAPIError,
    ItoAuthError,
    ItoClient,
    ItoNotFoundError,
    ItoRateLimitError,
    ItoValidationError,
)


BASE = "https://itomarkets.com/api/v1"


@pytest.fixture
def client():
    c = ItoClient("ito_test_key_123", max_retries=0)
    yield c
    c.close()


class TestBaskets:
    @respx.mock
    def test_list(self, client: ItoClient):
        respx.get(f"{BASE}/baskets").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": [{"basket_id": "ai-frontier"}], "meta": {"total": 1}
            })
        )
        result = client.baskets.list()
        assert result["success"] is True
        assert result["data"][0]["basket_id"] == "ai-frontier"

    @respx.mock
    def test_get(self, client: ItoClient):
        respx.get(f"{BASE}/baskets/ai-frontier").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"basket_id": "ai-frontier", "name": "AI Frontier"}
            })
        )
        result = client.baskets.get("ai-frontier")
        assert result["data"]["name"] == "AI Frontier"

    @respx.mock
    def test_price(self, client: ItoClient):
        respx.get(f"{BASE}/baskets/ai-frontier/price").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"current_price": 42.5}
            })
        )
        result = client.baskets.price("ai-frontier")
        assert result["data"]["current_price"] == 42.5

    @respx.mock
    def test_history(self, client: ItoClient):
        respx.get(f"{BASE}/baskets/ai-frontier/history").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"basket_prices": [42.1, 42.3]}
            })
        )
        result = client.baskets.history("ai-frontier", hours=24)
        assert len(result["data"]["basket_prices"]) == 2

    @respx.mock
    def test_metrics(self, client: ItoClient):
        respx.get(f"{BASE}/baskets/ai-frontier/metrics").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"volatility": 11.4}
            })
        )
        result = client.baskets.metrics("ai-frontier")
        assert result["data"]["volatility"] == 11.4

    @respx.mock
    def test_underlyers(self, client: ItoClient):
        respx.get(f"{BASE}/baskets/ai-frontier/underlyers").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"underlyers": [{"identifier": "m1", "weight": 0.5}]}
            })
        )
        result = client.baskets.underlyers("ai-frontier")
        assert result["data"]["underlyers"][0]["weight"] == 0.5


class TestMarkets:
    @respx.mock
    def test_search(self, client: ItoClient):
        respx.get(f"{BASE}/markets/search").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": [{"market_id": "will-x-happen"}]
            })
        )
        result = client.markets.search(category="crypto")
        assert result["data"][0]["market_id"] == "will-x-happen"

    @respx.mock
    def test_get(self, client: ItoClient):
        respx.get(f"{BASE}/markets/will-x-happen").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"market_id": "will-x-happen", "status": "open"}
            })
        )
        result = client.markets.get("will-x-happen")
        assert result["data"]["status"] == "open"

    @respx.mock
    def test_history(self, client: ItoClient):
        respx.get(f"{BASE}/markets/will-x-happen/history").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"series": [{"date": "2026-01-01", "close_price": 0.55}]}
            })
        )
        result = client.markets.history("will-x-happen", days=30)
        assert len(result["data"]["series"]) == 1


class TestData:
    @respx.mock
    def test_orderbook(self, client: ItoClient):
        route = respx.get(f"{BASE}/data/orderbook").mock(
            return_value=httpx.Response(200, json={
                "success": True,
                "data": {"venue": "polymarket", "snapshots": [{"bid_price": 0.60}]},
                "meta": {"rows": 1}
            })
        )
        result = client.data.orderbook(
            venue="polymarket",
            start="2026-06-01T00:00:00Z",
            end="2026-06-01T01:00:00Z",
            market_id="will-x-happen",
        )
        assert result["data"]["snapshots"][0]["bid_price"] == 0.60
        assert route.calls.last.request.url.params["market_id"] == "will-x-happen"

    @respx.mock
    def test_spot_klines(self, client: ItoClient):
        route = respx.get(f"{BASE}/data/spot/klines").mock(
            return_value=httpx.Response(200, json={
                "success": True,
                "data": {"symbol": "BTC", "interval": 300, "klines": [{"close": 97267.4}]},
                "meta": {"rows": 1}
            })
        )
        result = client.data.spot_klines(
            symbol="BTC",
            start="2026-06-01T00:00:00Z",
            end="2026-06-01T01:00:00Z",
        )
        assert result["data"]["klines"][0]["close"] == 97267.4
        assert route.calls.last.request.url.params["interval"] == "300"

    @respx.mock
    def test_prices(self, client: ItoClient):
        respx.get(f"{BASE}/data/prices").mock(
            return_value=httpx.Response(200, json={
                "success": True,
                "data": {"m1": [{"date": "2026-01-01", "close_price": 0.5}]},
                "meta": {"market_count": 1}
            })
        )
        result = client.data.prices(["m1", "m2"], days=30)
        assert "m1" in result["data"]


class TestBacktests:
    @respx.mock
    def test_strategies(self, client: ItoClient):
        respx.get(f"{BASE}/backtests/atop/strategies").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"strategies": [{"strategy_id": "wsc_crypto"}]}
            })
        )
        result = client.backtests.strategies()
        assert result["data"]["strategies"][0]["strategy_id"] == "wsc_crypto"

    @respx.mock
    def test_validate(self, client: ItoClient):
        respx.post(f"{BASE}/backtests/atop/validate").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"status": "validated"}
            })
        )
        result = client.backtests.validate(
            strategy_id="wsc_crypto",
            dataset_id="clickhouse:ito_hot.platform_orderbook_l2",
            venues=["polymarket"],
            date_range={"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z"},
            basket_id="middle-east-conflict",
        )
        assert result["data"]["status"] == "validated"

    @respx.mock
    def test_submit(self, client: ItoClient):
        respx.post(f"{BASE}/backtests/atop").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"run_id": "atop_123", "status": "accepted"}
            })
        )
        result = client.backtests.submit(
            strategy_id="wsc_crypto",
            dataset_id="clickhouse:ito_hot.platform_orderbook_l2",
            venues=["polymarket"],
            date_range={"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z"},
        )
        assert result["data"]["run_id"] == "atop_123"

    @respx.mock
    def test_get_result(self, client: ItoClient):
        respx.get(f"{BASE}/backtests/atop/atop_123").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"run_id": "atop_123", "status": "succeeded", "metrics": {"pnl_usd": 100}}
            })
        )
        result = client.backtests.get_result("atop_123")
        assert result["data"]["status"] == "succeeded"

    @respx.mock
    def test_orderbook(self, client: ItoClient):
        route = respx.get(f"{BASE}/backtests/atop/orderbook").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"rows": [{"best_bid": 0.6}], "total": 1}
            })
        )
        result = client.backtests.orderbook(
            start="2026-06-01T00:00:00Z",
            end="2026-06-01T01:00:00Z",
            source="platform_l2",
        )
        assert result["data"]["rows"][0]["best_bid"] == 0.6
        assert route.calls.last.request.url.params["source"] == "platform_l2"

    @respx.mock
    def test_dataset(self, client: ItoClient):
        route = respx.post(f"{BASE}/backtests/atop/dataset").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"symbol": "BTC", "windows": [{}], "spot_klines": [{}]}
            })
        )
        result = client.backtests.dataset(
            symbol="BTC",
            start="2026-02-01T00:00:00Z",
            end="2026-02-08T00:00:00Z",
            include_l2=True,
        )
        assert result["data"]["symbol"] == "BTC"
        body = json.loads(route.calls.last.request.content)
        assert body["include_l2"] is True

    @respx.mock
    def test_run_returns_result_on_success(self, client: ItoClient):
        respx.post(f"{BASE}/backtests/atop").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"run_id": "atop_ok", "status": "accepted"}
            })
        )
        respx.get(f"{BASE}/backtests/atop/atop_ok").mock(
            return_value=httpx.Response(200, json={
                "success": True,
                "data": {"run_id": "atop_ok", "status": "succeeded", "metrics": {"pnl_usd": 100}},
            })
        )
        result = client.backtests.run(
            strategy_id="wsc_crypto",
            dataset_id="clickhouse:ito_hot.platform_orderbook_l2",
            venues=["polymarket"],
            date_range={"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z"},
        )
        assert result["data"]["metrics"]["pnl_usd"] == 100

    @respx.mock
    def test_run_raises_on_failed_status(self, client: ItoClient):
        respx.post(f"{BASE}/backtests/atop").mock(
            return_value=httpx.Response(200, json={
                "success": True, "data": {"run_id": "atop_bad", "status": "accepted"}
            })
        )
        respx.get(f"{BASE}/backtests/atop/atop_bad").mock(
            return_value=httpx.Response(200, json={
                "success": True,
                "data": {"run_id": "atop_bad", "status": "failed", "error": "dataset window empty"},
            })
        )
        with pytest.raises(ItoAPIError, match="dataset window empty"):
            client.backtests.run(
                strategy_id="wsc_crypto",
                dataset_id="clickhouse:ito_hot.platform_orderbook_l2",
                venues=["polymarket"],
                date_range={"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z"},
            )


class TestErrorHandling:
    @respx.mock
    def test_401_raises_auth_error(self, client: ItoClient):
        respx.get(f"{BASE}/baskets").mock(
            return_value=httpx.Response(401, json={"message": "Invalid API key"})
        )
        with pytest.raises(ItoAuthError) as exc_info:
            client.baskets.list()
        assert exc_info.value.status_code == 401

    @respx.mock
    def test_404_raises_not_found(self, client: ItoClient):
        respx.get(f"{BASE}/markets/nonexistent").mock(
            return_value=httpx.Response(404, json={"message": "Market not found"})
        )
        with pytest.raises(ItoNotFoundError):
            client.markets.get("nonexistent")

    @respx.mock
    def test_400_raises_validation_error(self, client: ItoClient):
        respx.get(f"{BASE}/data/orderbook").mock(
            return_value=httpx.Response(400, json={"message": "venue parameter is required"})
        )
        with pytest.raises(ItoValidationError):
            client.data.orderbook(venue="", start="2026-06-01T00:00:00Z", end="2026-06-01T01:00:00Z")

    @respx.mock
    def test_429_raises_rate_limit_error(self, client: ItoClient):
        respx.get(f"{BASE}/baskets").mock(
            return_value=httpx.Response(429, json={"message": "Rate limit exceeded"},
                                       headers={"Retry-After": "60"})
        )
        with pytest.raises(ItoRateLimitError) as exc_info:
            client.baskets.list()
        assert exc_info.value.retry_after == 60.0


class TestClientLifecycle:
    def test_context_manager(self):
        with ItoClient("ito_test") as client:
            assert client.baskets is not None
            assert client.markets is not None
            assert client.data is not None
            assert client.backtests is not None

    def test_repr(self):
        client = ItoClient("ito_test")
        assert "itomarkets.com" in repr(client)
        client.close()
