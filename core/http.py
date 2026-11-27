from __future__ import annotations
import json
import urllib.request

USER_AGENT = "crypto-recon/1.0"
_CACHE = {}

def get_json(url: str, timeout: int = 10) -> dict | None:
    if url in _CACHE:
        return _CACHE[url]
        
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read().decode())
            _CACHE[url] = data
            return data
    except Exception:
        return None

def get_text(url: str, timeout: int = 10) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "ignore")
    except Exception:
        return None