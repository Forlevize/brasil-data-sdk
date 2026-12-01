"""Clients for Brazilian public data APIs."""
from .ibge import IBGE
from .bcb import BCB
from .brasilapi import BrasilAPI
from .pncp import PNCP
from .transparency import Transparency
from ._http import APIError

__all__ = ["IBGE", "BCB", "BrasilAPI", "PNCP", "Transparency", "APIError"]
__version__ = "0.2.0"
