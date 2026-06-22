"""Backtest endpoints: strategies, datasets, execution models, run lifecycle."""

from __future__ import annotations

import time
from typing import Any

from ito._http import HttpTransport


class Backtests:
    """Run ATOP strategy backtests on hosted replay datasets."""

    def __init__(self, http: HttpTransport) -> None:
        self._http = http

    def strategies(self) -> dict[str, Any]:
        """List dispatchable strategy templates with parameter schemas."""
        return self._http.get("/backtests/atop/strategies")

    def create_strategy(
        self,
        strategy_id: str,
        name: str,
        template_strategy_id: str,
        venues: list[str],
        default_params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a custom strategy from an approved template."""
        return self._http.post(
            "/backtests/atop/strategies",
            json={
                "strategy_id": strategy_id,
                "name": name,
                "template_strategy_id": template_strategy_id,
                "venues": venues,
                "default_params": default_params or {},
            },
        )

    def custom_strategies(self) -> dict[str, Any]:
        """List custom strategies created through the API."""
        return self._http.get("/backtests/atop/custom-strategies")

    def datasets(self) -> dict[str, Any]:
        """List registered ClickHouse replay datasets."""
        return self._http.get("/backtests/atop/datasets")

    def execution_models(self) -> dict[str, Any]:
        """List fill/execution models for replay runs."""
        return self._http.get("/backtests/atop/execution-models")

    def validate(
        self,
        strategy_id: str,
        dataset_id: str,
        venues: list[str],
        date_range: dict[str, str],
        params: dict[str, Any] | None = None,
        execution: dict[str, Any] | None = None,
        budgets: dict[str, Any] | None = None,
        basket_id: str | None = None,
    ) -> dict[str, Any]:
        """Validate a run spec without dispatching (dry run).

        Args:
            strategy_id: Strategy to run.
            dataset_id: ClickHouse dataset identifier.
            venues: List of venues (e.g. ['polymarket']).
            date_range: {'start': ISO8601, 'end': ISO8601}.
            params: Strategy-specific parameters.
            execution: Execution model config (fill_model, latency_ms, etc.).
            budgets: Resource budgets (max_wall_clock_seconds, max_rows, max_cost_usd).
            basket_id: Optional — restrict replay to markets in this basket.
        """
        body = self._build_spec(
            strategy_id, dataset_id, venues, date_range, params, execution, budgets, basket_id
        )
        return self._http.post("/backtests/atop/validate", json=body)

    def plan(
        self,
        name: str,
        base_spec: dict[str, Any],
        windows: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Validate a multi-window experiment plan without dispatching jobs."""
        return self._http.post(
            "/backtests/atop/plan",
            json={"name": name, "base_spec": base_spec, "windows": windows},
        )

    def submit(
        self,
        strategy_id: str,
        dataset_id: str,
        venues: list[str],
        date_range: dict[str, str],
        params: dict[str, Any] | None = None,
        execution: dict[str, Any] | None = None,
        budgets: dict[str, Any] | None = None,
        basket_id: str | None = None,
    ) -> dict[str, Any]:
        """Submit a backtest for execution. Returns run_id to poll.

        Args:
            strategy_id: Strategy to run.
            dataset_id: ClickHouse dataset identifier.
            venues: List of venues (e.g. ['polymarket']).
            date_range: {'start': ISO8601, 'end': ISO8601}.
            params: Strategy-specific parameters.
            execution: Execution model config.
            budgets: Resource budgets.
            basket_id: Optional — restrict replay to markets in this basket.
        """
        body = self._build_spec(
            strategy_id, dataset_id, venues, date_range, params, execution, budgets, basket_id
        )
        return self._http.post("/backtests/atop", json=body)

    def get_result(self, run_id: str) -> dict[str, Any]:
        """Get run status or result artifact (202 while running, 200 when complete)."""
        return self._http.get(f"/backtests/atop/{run_id}")

    def run(
        self,
        strategy_id: str,
        dataset_id: str,
        venues: list[str],
        date_range: dict[str, str],
        params: dict[str, Any] | None = None,
        execution: dict[str, Any] | None = None,
        budgets: dict[str, Any] | None = None,
        basket_id: str | None = None,
        poll_interval: float = 5.0,
        timeout: float = 3600.0,
    ) -> dict[str, Any]:
        """Submit and poll until completion (convenience wrapper).

        Returns the final result when status is 'succeeded' or 'failed'.
        Raises TimeoutError if timeout exceeded.
        """
        submission = self.submit(
            strategy_id=strategy_id,
            dataset_id=dataset_id,
            venues=venues,
            date_range=date_range,
            params=params,
            execution=execution,
            budgets=budgets,
            basket_id=basket_id,
        )

        run_id = submission["data"]["run_id"]
        start = time.monotonic()

        while True:
            if time.monotonic() - start > timeout:
                raise TimeoutError(f"Backtest {run_id} did not complete within {timeout}s")

            result = self.get_result(run_id)
            status = result.get("data", {}).get("status", "")

            if status in ("succeeded", "failed", "error"):
                return result

            time.sleep(poll_interval)

    @staticmethod
    def _build_spec(
        strategy_id: str,
        dataset_id: str,
        venues: list[str],
        date_range: dict[str, str],
        params: dict[str, Any] | None,
        execution: dict[str, Any] | None,
        budgets: dict[str, Any] | None,
        basket_id: str | None,
    ) -> dict[str, Any]:
        spec: dict[str, Any] = {
            "strategy_id": strategy_id,
            "dataset_id": dataset_id,
            "venues": venues,
            "date_range": date_range,
        }
        if params:
            spec["params"] = params
        if execution:
            spec["execution"] = execution
        if budgets:
            spec["budgets"] = budgets
        if basket_id:
            spec["basket_id"] = basket_id
        return spec
