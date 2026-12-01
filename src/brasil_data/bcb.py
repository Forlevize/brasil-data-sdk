from datetime import date
from ._http import get_json


class BCB:
    """Read economic time series from Banco Central's SGS API."""
    BASE = "https://api.bcb.gov.br/dados/serie/bcdata.sgs"

    def __init__(self, *, timeout=20):
        self.timeout = timeout

    def series(self, code, *, start=None, end=None, last=None):
        if type(code) is not int or code <= 0:
            raise ValueError("code must be a positive integer")
        params = {"formato": "json"}
        path = f"{self.BASE}.{code}/dados"
        if last is not None:
            if start is not None or end is not None or type(last) is not int or last <= 0:
                raise ValueError("last must be positive and cannot be combined with dates")
            path += f"/ultimos/{last}"
        else:
            if start is None or end is None:
                raise ValueError("provide both start and end (YYYY-MM-DD), or last")
            start_date, end_date = date.fromisoformat(start), date.fromisoformat(end)
            if start_date > end_date:
                raise ValueError("start cannot be after end")
            params.update(dataInicial=start_date.strftime("%d/%m/%Y"), dataFinal=end_date.strftime("%d/%m/%Y"))
        return get_json(path, params, timeout=self.timeout)
