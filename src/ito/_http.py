"""HTTP transport layer with retry logic and error mapping."""

from __future__ import annotations

import time
from importlib.metadata import PackageNotFoundError, version
from typing import Any

import httpx

from ito.exceptions import (
    ItoAPIError,
    ItoAuthError,
    ItoNotFoundError,
    ItoRateLimitError,
    ItoValidationError,
)

try:
    _SDK_VERSION = version("ito-markets")
except PackageNotFoundError:  # running from a source tree without an install
    _SDK_VERSION = "0.0.0"

DEFAULT_BASE_URL = "https://itomarkets.com/api/v1"
DEFAULT_TIMEOUT = 30.0
MAX_RETRIES = 3
RETRY_BACKOFF_FACTOR = 1.0
# 429 is handled by its own branch in _request, so it is intentionally absent here.
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}


class HttpTransport:
    """Handles HTTP requests with retries and error mapping."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._client = httpx.Client(
            base_url=self._base_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": f"ito-python/{_SDK_VERSION}",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    def get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._request("POST", path, json=json)

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        last_exc: Exception | None = None

        for attempt in range(self._max_retries + 1):
            try:
                response = self._client.request(
                    method,
                    path,
                    params=_clean_params(params),
                    json=json,
                )

                if response.status_code == 429:
                    retry_after = _parse_retry_after(response)
                    if attempt < self._max_retries:
                        time.sleep(retry_after or (RETRY_BACKOFF_FACTOR * (2**attempt)))
                        continue
                    raise ItoRateLimitError(
                        retry_after=retry_after,
                        status_code=429,
                        response_body=_safe_json(response),
                    )

                if response.status_code in RETRYABLE_STATUS_CODES and attempt < self._max_retries:
                    time.sleep(RETRY_BACKOFF_FACTOR * (2**attempt))
                    continue

                return self._handle_response(response)

            except httpx.TransportError as e:
                last_exc = e
                if attempt < self._max_retries:
                    time.sleep(RETRY_BACKOFF_FACTOR * (2**attempt))
                    continue

        raise ItoAPIError(
            f"Request failed after {self._max_retries + 1} attempts: {last_exc}",
            status_code=None,
        )

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        body = _safe_json(response)

        if response.status_code == 401:
            msg = body.get("message", "Unauthorized") if body else "Unauthorized"
            raise ItoAuthError(msg, status_code=401, response_body=body)

        if response.status_code == 403:
            msg = body.get("message", "Forbidden") if body else "Forbidden"
            raise ItoAuthError(msg, status_code=403, response_body=body)

        if response.status_code == 404:
            msg = body.get("message", "Not found") if body else "Not found"
            raise ItoNotFoundError(msg, status_code=404, response_body=body)

        if response.status_code == 400:
            msg = body.get("message", "Bad request") if body else "Bad request"
            raise ItoValidationError(msg, status_code=400, response_body=body)

        if response.status_code >= 400:
            msg = body.get("message", f"HTTP {response.status_code}") if body else f"HTTP {response.status_code}"
            raise ItoAPIError(msg, status_code=response.status_code, response_body=body)

        if body is None:
            raise ItoAPIError(
                f"Non-JSON response (status {response.status_code})",
                status_code=response.status_code,
            )

        return body

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "HttpTransport":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()


def _clean_params(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if params is None:
        return None
    return {k: v for k, v in params.items() if v is not None}


def _parse_retry_after(response: httpx.Response) -> float | None:
    val = response.headers.get("Retry-After")
    if val is None:
        return None
    try:
        return float(val)
    except ValueError:
        return None


def _safe_json(response: httpx.Response) -> dict[str, Any] | None:
    try:
        return response.json()
    except Exception:
        return None
