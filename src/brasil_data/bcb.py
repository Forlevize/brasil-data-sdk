from datetime import date, datetime, timedelta, timezone
from urllib.error import HTTPError
from ._http import APIError, get_json, get_sgs_csv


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
        try:
            return get_json(path, params, timeout=self.timeout)
        except APIError as exc:
            if not isinstance(exc.__cause__, HTTPError) or exc.__cause__.code != 304:
                raise
            # Preserve the exact requested series, range or observation count.
            return get_sgs_csv(path, params, timeout=self.timeout)

    def selic_target(self, *, last=1):
        """SGS 432 latest returned rows; for a date-bounded rate use selic_as_of()."""
        return self.series(432, last=last)

    def selic_as_of(self, *, as_of=None, last=1):
        """Return up to last SGS 432 observations no later than a reference date.

        Default reference date is today's date in Brasilia (UTC-03:00).
        Unlike selic_target(), this explicitly excludes future observations.
        """
        today = datetime.now(timezone(timedelta(hours=-3))).date()
        cutoff = today if as_of is None else date.fromisoformat(as_of)
        if cutoff > today:
            raise ValueError("as_of cannot be in the future")
        if type(last) is not int or not 1 <= last <= 120:
            raise ValueError("last must be between 1 and 120")
        start = cutoff - timedelta(days=2 * last + 14)
        rows = self.series(432, start=start.isoformat(), end=cutoff.isoformat())
        try:
            dated = [(datetime.strptime(row["data"], "%d/%m/%Y").date(), row)
                     for row in (rows or [])]
        except (ValueError, TypeError, KeyError) as exc:
            raise APIError("Unexpected date in SGS 432 response") from exc
        eligible = sorted((pair for pair in dated if start <= pair[0] <= cutoff),
                          key=lambda pair: pair[0])
        if not eligible:
            raise APIError("No SGS 432 observations in the requested historical window")
        return [row for _, row in eligible[-last:]]

    def ipca(self, *, last=12):
        """SGS 433, monthly percentage change."""
        return self.series(433, last=last)

    def usd_brl(self, *, last=1):
        """SGS 1, daily US dollar selling rate."""
        return self.series(1, last=last)
