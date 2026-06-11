# polytv/hls.py
import re
import requests
from urllib.parse import urljoin
from PySide6.QtCore import QThread, Signal





_TIMEOUT = 12
_HLS_CONTENT_TYPES = (
    "application/vnd.apple.mpegurl",
    "application/x-mpegurl",
    "audio/mpegurl",
    "audio/x-mpegurl",
)
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}





def _is_hls_url(url: str) -> bool:
    path = url.lower().split("?")[0]
    return path.endswith(".m3u8") or path.endswith(".m3u")


def _parse_variants(text: str, base_url: str) -> list:
    variants = []
    lines = text.splitlines()
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        if line.startswith("#EXT-X-STREAM-INF"):
            bw = 0
            m = re.search(r"BANDWIDTH=(\d+)", line, re.IGNORECASE)
            
            if m:
                bw = int(m.group(1))
            
            if i + 1 < len(lines):
                uri = lines[i + 1].strip()
                
                if uri and not uri.startswith("#"):
                    if not (uri.startswith("http://") or uri.startswith("https://")):
                        uri = urljoin(base_url, uri)
                    variants.append((bw, uri))
                    i += 2
                    continue
        i += 1
    return variants


def _pick_lowest_variant(variants: list) -> str:
    variants.sort(key=lambda x: x[0])
    return variants[0][1]


def _resolve_best_variant(url: str) -> str:
    try:
        session = requests.Session()
        r = session.get(url, timeout=_TIMEOUT, headers=_HEADERS, allow_redirects=True)
        r.raise_for_status()

        ct = r.headers.get("content-type", "").lower().split(";")[0].strip()
        final_url = r.url
        text = r.text.strip()

        is_hls = any(c in ct for c in _HLS_CONTENT_TYPES) or _is_hls_url(url)

        if not is_hls or not text.startswith("#EXTM3U"):
            return final_url

        if "#EXT-X-STREAM-INF" not in text:
            return final_url

        variants = _parse_variants(text, final_url)
        if not variants:
            return final_url

        chosen = _pick_lowest_variant(variants)

        try:
            rv = session.get(chosen, timeout=_TIMEOUT, headers=_HEADERS, allow_redirects=True)
            rv.raise_for_status()
            return rv.url
        except Exception:
            return chosen
    except requests.exceptions.Timeout:
        return url
    except requests.exceptions.ConnectionError:
        return url
    except Exception:
        return url





class HLSResolver(QThread):
    resolved = Signal(str, str)

    def __init__(self, url: str, label: str, parent=None):
        super().__init__(parent)
        self._url = url
        self._label = label

    def run(self):
        if _is_hls_url(self._url):
            final = _resolve_best_variant(self._url)
        else:
            final = self._url
        
        self.resolved.emit(final, self._label)