import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class APIError(RuntimeError):
    """An upstream request failed or returned invalid JSON."""


def get_json(url, params=None, *, timeout=20):
    if params:
        url += "?" + urlencode(params)
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "brasil-data-sdk/0.1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        raise APIError(f"HTTP {exc.code} from public data provider") from exc
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise APIError("Public data request failed or returned invalid JSON") from exc
