"""Exception hierarchy for the Ito SDK."""

from __future__ import annotations

from typing import Any


class ItoAPIError(Exception):
    """Base exception for all Ito API errors."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        response_body: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status={self.status_code}, message={self.args[0]!r})"


class ItoAuthError(ItoAPIError):
    """401 Unauthorized — missing or invalid API key."""


class ItoRateLimitError(ItoAPIError):
    """429 Too Many Requests — rate limit exceeded."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: float | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class ItoNotFoundError(ItoAPIError):
    """404 Not Found — resource does not exist."""


class ItoValidationError(ItoAPIError):
    """400 Bad Request — validation failed."""
