"""Clients for Brazilian public data APIs."""
from .ibge import IBGE
from .bcb import BCB
from ._http import APIError

__all__ = ["IBGE", "BCB", "APIError"]
__version__ = "0.1.0"
