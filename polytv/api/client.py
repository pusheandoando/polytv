# polytv/api/client.py
import json
import time
import requests
from pathlib import Path





_BASE = "https://iptv-org.github.io/api"
_TTL = 21600





def _fetch(url: str, path: Path) -> list:
    if path.exists() and (time.time() - path.stat().st_mtime) < _TTL:
        return json.loads(path.read_text("utf-8"))

    r = requests.get(url, timeout=20, headers={"Accept-Encoding": "gzip"})
    r.raise_for_status()
    data = r.json()
    path.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    return data


def get_channels(cache: Path) -> list:
    return _fetch(f"{_BASE}/channels.json", cache / "channels.json")


def get_streams(cache: Path) -> list:
    return _fetch(f"{_BASE}/streams.json", cache / "streams.json")


def get_countries(cache: Path) -> list:
    return _fetch(f"{_BASE}/countries.json", cache / "countries.json")