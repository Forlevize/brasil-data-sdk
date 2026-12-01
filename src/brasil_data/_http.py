import json
import csv
import io
import re
import socket
import ssl
from http.client import HTTPException
from urllib.parse import urlsplit
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class APIError(RuntimeError):
    """An upstream request failed or returned invalid JSON."""


def _get(url, params=None, *, timeout=20, headers=None, parser=json.load, accept="application/json"):
    if params:
        url += "?" + urlencode(params)
    host = urlsplit(url).hostname or 'provider'
    for attempt in range(2):
        request = Request(url, headers={
            "Accept": accept,
            "User-Agent": "brasil-data-sdk/0.3.1",
        })
        for name, value in (headers or {}).items():
            request.add_unredirected_header(name, value)
        if attempt:
            request.add_header("Cache-Control", "no-cache, no-store, max-age=0")
            request.add_header("Pragma", "no-cache")
        try:
            with urlopen(request, timeout=timeout) as response:
                if response.status == 204:
                    return None
                return parser(response)
        except HTTPError as exc:
            exc.close()
            if exc.code == 304 and not attempt:
                continue
            if exc.code == 304:
                raise APIError("HTTP 304 from public data provider after cache revalidation; no response body available") from exc
            raise APIError(f"HTTP {exc.code} from public data provider") from exc
        except URLError as exc:
            reason = exc.reason
            if isinstance(reason, TimeoutError):
                message = f"Timeout connecting to {host} ({timeout}s)"
            elif isinstance(reason, ssl.SSLError):
                message = f"TLS connection error from {host} ({type(reason).__name__})"
            elif isinstance(reason, socket.gaierror):
                message = f"DNS resolution failed for {host}"
            else:
                message = f"Connection to {host} failed ({type(reason).__name__})"
            raise APIError(message) from exc
        except TimeoutError as exc:
            raise APIError(f"Timeout reading response from {host} ({timeout}s)") from exc
        except (ValueError, UnicodeError) as exc:
            raise APIError(f"Invalid response format from {host} ({type(exc).__name__})") from exc
        except (OSError, HTTPException) as exc:
            raise APIError(f"Response transport failed from {host} ({type(exc).__name__})") from exc


def get_json(url, params=None, *, timeout=20, headers=None):
    return _get(url, params, timeout=timeout, headers=headers)


def _parse_sgs_csv(response):
    text = response.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text), delimiter=";")
    if reader.fieldnames != ["data", "valor"]:
        raise ValueError("Unexpected SGS CSV columns")
    rows = []
    for row in reader:
        if None in row or row["data"] is None or row["valor"] is None:
            raise ValueError("Malformed SGS CSV row")
        datetime.strptime(row["data"], "%d/%m/%Y")
        value = row["valor"].replace(",", ".")
        if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value):
            raise ValueError("Unexpected SGS numeric value")
        rows.append({"data": row["data"], "valor": value})
    return rows


def get_sgs_csv(url, params, *, timeout=20):
    """Fetch the same SGS query in its alternate official CSV format."""
    return _get(url, {**params, "formato": "csv"}, timeout=timeout,
                parser=_parse_sgs_csv, accept="text/csv")
