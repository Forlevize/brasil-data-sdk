import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class APIError(RuntimeError):
    """An upstream request failed or returned invalid JSON."""


def get_json(url, params=None, *, timeout=20, headers=None):
    if params:
        url += "?" + urlencode(params)
    for attempt in range(2):
        request = Request(url, headers={
            "Accept": "application/json",
            "User-Agent": "brasil-data-sdk/0.2.2",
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
                return json.load(response)
        except HTTPError as exc:
            exc.close()
            if exc.code == 304 and not attempt:
                continue
            if exc.code == 304:
                raise APIError("HTTP 304 from public data provider after cache revalidation; no response body available") from exc
            raise APIError(f"HTTP {exc.code} from public data provider") from exc
        except (URLError, TimeoutError, ValueError, OSError) as exc:
            raise APIError("Public data request failed or returned invalid JSON") from exc
