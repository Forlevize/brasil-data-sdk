"""Authenticated access to public federal government transparency data."""
import os
from ._http import get_json
from ._validation import positive


class Transparency:
    BASE = "https://api.portaldatransparencia.gov.br/api-de-dados"

    def __init__(self, api_key=None, *, timeout=20):
        self._key = api_key if api_key is not None else os.environ.get("PORTAL_TRANSPARENCIA_API_KEY")
        if not isinstance(self._key, str) or not self._key.strip():
            raise ValueError("Set PORTAL_TRANSPARENCIA_API_KEY or pass api_key")
        self.timeout = timeout

    def amendments(self, *, year=None, page=1):
        """Return one page of parliamentary amendments."""
        params = {"pagina": positive(page, "page")}
        if year is not None:
            params["ano"] = positive(year, "year")
        return get_json(f"{self.BASE}/emendas", params, timeout=self.timeout,
                        headers={"chave-api-dados": self._key})
