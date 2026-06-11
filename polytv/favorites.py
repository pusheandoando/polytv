# polytv/favorites.py
import json
from polytv import router





def _path():
    router.APP_DIR.mkdir(parents=True, exist_ok=True)
    return router.APP_DIR / "favorites.json"


def load() -> list:
    p = _path()
    
    if not p.exists():
        return []
    
    try:
        return json.loads(p.read_text("utf-8"))
    except Exception:
        return []


def save(favorites: list):
    _path().write_text(json.dumps(favorites, ensure_ascii=False, indent=2), "utf-8")


def add(entry: dict) -> list:
    favs = load()
    url = entry.get("url")
    
    if not any(f.get("url") == url for f in favs):
        favs.append(entry)
        save(favs)
    return favs


def remove(url: str) -> list:
    favs = [f for f in load() if f.get("url") != url]
    save(favs)
    return favs


def is_favorite(url: str) -> bool:
    return any(f.get("url") == url for f in load())