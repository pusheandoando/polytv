# polytv/router.py
import sys
from pathlib import Path





def _app_dir() -> Path:
    if sys.platform == "win32":
        base = Path.home() / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"
    return base / "polytv"





APP_DIR = _app_dir()
CACHE_DIR = APP_DIR / "cache"





def init():
    APP_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)