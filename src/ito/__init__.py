"""Ito Markets Python SDK — prediction market data, baskets, and backtesting."""

from importlib.metadata import PackageNotFoundError, version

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

try:
    __version__ = version("ito-markets")
except PackageNotFoundError:  # running from a source tree without an install
    __version__ = "0.0.0"
