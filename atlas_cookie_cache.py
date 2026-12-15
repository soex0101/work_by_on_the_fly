"""
Share the services.atlas.bayern.de session cookie across runs and scripts
(vertex/runtime.py, dashed_detection/download_wms.py), keyed by proxy line,
so each run doesn't repeat the ~40 s browser login.

A stale cookie is safe: the WMS answers 401, the caller drops the entry and
logs in again.
"""
import json
import os
import time

CACHE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "atlas_cookie_cache.json")
COOKIE_TTL = 900  # 15 minutes, same lifetime vertex used within one run


def _read():
    try:
        with open(CACHE_PATH) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _write(data):
    tmp_path = f"{CACHE_PATH}.{os.getpid()}.tmp"
    with open(tmp_path, "w") as f:
        json.dump(data, f)
    os.chmod(tmp_path, 0o600)
    os.replace(tmp_path, CACHE_PATH)


def load(proxy_line):
    """Return (cookie, created_at) if a fresh cookie is cached for this proxy, else None."""
    entry = _read().get(str(proxy_line))
    if entry and time.time() - entry["created_at"] < COOKIE_TTL:
        return entry["cookie"], entry["created_at"]
    return None


def save(proxy_line, cookie, created_at):
    data = _read()
    data[str(proxy_line)] = {"cookie": cookie, "created_at": created_at}
    _write(data)


def drop(proxy_line):
    data = _read()
    if data.pop(str(proxy_line), None) is not None:
        _write(data)
