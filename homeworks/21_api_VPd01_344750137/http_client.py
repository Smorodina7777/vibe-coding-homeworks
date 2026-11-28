import json
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


def get(url, params=None, timeout=10):
    if urlsplit(url).scheme not in {"https", "http"}:
        raise ValueError("Укажи URL, начинающийся с https:// или http://")
    if params:
        url += ("&" if "?" in url else "?") + urlencode(params)
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "ZeroCoder-API-Homework/1.0"})
    with urlopen(request, timeout=timeout) as response:
        if not 200 <= response.status < 300:
            raise ValueError(f"HTTP {response.status}")
        return json.load(response)
