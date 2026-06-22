"""Ito Markets Python SDK — prediction market data, baskets, and backtesting."""

from ito.client import ItoClient
from ito.exceptions import (
    ItoAPIError,
    ItoAuthError,
    ItoNotFoundError,
    ItoRateLimitError,
    ItoValidationError,
)

__all__ = [
    "ItoClient",
    "ItoAPIError",
    "ItoAuthError",
    "ItoNotFoundError",
    "ItoRateLimitError",
    "ItoValidationError",
]

__version__ = "0.1.0"
