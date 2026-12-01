"""Company and postal code lookup via the community BrasilAPI service."""
from ._http import get_json
from ._validation import cep_code, cnpj_code


class BrasilAPI:
    BASE = "https://brasilapi.com.br/api"

    def __init__(self, *, timeout=20):
        self.timeout = timeout

    def cnpj(self, value):
        """Return public company registration data; validates format, not check digits."""
        return get_json(f"{self.BASE}/cnpj/v1/{cnpj_code(value)}", timeout=self.timeout)

    def cep(self, value):
        """Return postal address information."""
        return get_json(f"{self.BASE}/cep/v1/{cep_code(value)}", timeout=self.timeout)
