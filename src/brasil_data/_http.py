import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class APIError(RuntimeError):
    """An upstream request failed or returned invalid JSON."""


def get_json(url, params=None, *, timeout=20, headers=None):
    if params:
        url += "?" + urlencode(params)
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "brasil-data-sdk/0.2.1"})
    for name, value in (headers or {}).items():
        request.add_unredirected_header(name, value)
    try:
        with urlopen(request, timeout=timeout) as response:
            if response.status == 204:
                return None
            return json.load(response)
    except HTTPError as exc:
        raise APIError(f"HTTP {exc.code} from public data provider") from exc
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise APIError("Public data request failed or returned invalid JSON") from exc
