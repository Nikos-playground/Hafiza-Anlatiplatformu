"""Kontrollü Türkçe Vikipedi API istemcisi.

Kurallar:
- Yalnızca tr.wikipedia.org (whitelist).
- Açıklayıcı User-Agent / Api-User-Agent.
- Tek eşzamanlı istek, istekler arası en az 2,2 saniye.
- 429/503 için Retry-After; üç denemeden fazla yok.
- Her yanıt diske önbelleğe yazılır; aynı istek tekrar ağa çıkmaz.
- Bu modül kendiliğinden istek yapmaz; çağıran kod açıkça çağırmalıdır.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import certifi
import requests

API_URL = "https://tr.wikipedia.org/w/api.php"
USER_AGENT = (
    "HafizaContentBuilder/0.2 "
    "(non-commercial local educational archive; contact: hafiza-local-project)"
)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = PROJECT_ROOT / "data" / "wiki_cache"
MIN_INTERVAL = 2.2
MAX_ATTEMPTS = 3
TIMEOUT = 25


class WikiClient:
    """Whitelist dışı adrese hiç çıkmayan, hız sınırlı API istemcisi."""

    def __init__(self, cache_dir: Path | None = None, min_interval: float = MIN_INTERVAL) -> None:
        self.cache_dir = cache_dir or CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.min_interval = min_interval
        self._last_request = 0.0
        self._lock = threading.Lock()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Api-User-Agent": USER_AGENT,
                "Accept": "application/json",
            }
        )
        self.request_count = 0
        self.cache_hits = 0

    def _cache_path(self, params: dict[str, Any]) -> Path:
        key = hashlib.sha256(urlencode(sorted(params.items())).encode("utf-8")).hexdigest()
        return self.cache_dir / f"{key}.json"

    def query(self, params: dict[str, Any]) -> dict[str, Any]:
        """Tek GET isteği; önbellek varsa ağ kullanılmaz."""
        payload = {"action": "query", "format": "json", "formatversion": "2", **params}
        cache_path = self._cache_path(payload)
        if cache_path.exists():
            try:
                cached = json.loads(cache_path.read_text(encoding="utf-8"))
                self.cache_hits += 1
                return cached
            except (OSError, json.JSONDecodeError):
                cache_path.unlink(missing_ok=True)

        with self._lock:
            wait = self.min_interval - (time.monotonic() - self._last_request)
            if wait > 0:
                time.sleep(wait)

            last_error: Exception | None = None
            for attempt in range(MAX_ATTEMPTS):
                try:
                    response = self.session.get(
                        API_URL, params=payload, verify=certifi.where(), timeout=TIMEOUT
                    )
                    self._last_request = time.monotonic()
                    self.request_count += 1
                    if response.status_code in (429, 503):
                        retry_after = float(response.headers.get("Retry-After", "5"))
                        if attempt < MAX_ATTEMPTS - 1:
                            time.sleep(min(max(retry_after, 5.0), 30.0))
                            continue
                    response.raise_for_status()
                    data = response.json()
                    if "error" in data:
                        raise RuntimeError(str(data["error"]))
                    cache_path.write_text(
                        json.dumps(data, ensure_ascii=False), encoding="utf-8"
                    )
                    return data
                except Exception as exc:  # noqa: BLE001 - ağ hatası raporlanır
                    last_error = exc
                    if attempt < MAX_ATTEMPTS - 1:
                        time.sleep(3.0 * (attempt + 1))
            raise RuntimeError(f"Wiki API hatası: {last_error}")

    def search(
        self, query: str, limit: int = 50, offset: int = 0
    ) -> tuple[list[str], str | None]:
        """Disiplin sözcükleriyle madde arar; sayfa başlıklarını döner."""
        params: dict[str, Any] = {
            "list": "search",
            "srsearch": query,
            "srnamespace": "0",
            "srlimit": str(limit),
            "sroffset": str(offset),
            "srprop": "",
        }
        data = self.query(params)
        titles = [
            item["title"]
            for item in data.get("query", {}).get("search", [])
            if item.get("title")
        ]
        next_offset = data.get("continue", {}).get("sroffset")
        return titles, str(next_offset) if next_offset is not None else None

    def category_members(
        self, category: str, limit: int = 50, continue_token: str | None = None
    ) -> tuple[list[str], str | None]:
        """Kategori veya SEARCH: ön ekli arama havuzundan başlık döner."""
        if category.startswith("SEARCH:"):
            return self.search(category.split(":", 1)[1], limit, int(continue_token or 0))
        params: dict[str, Any] = {
            "list": "categorymembers",
            "cmtitle": category,
            "cmnamespace": "0",
            "cmtype": "page",
            "cmlimit": str(limit),
            "cmprop": "title",
        }
        if continue_token:
            params["cmcontinue"] = continue_token
        data = self.query(params)
        members = data.get("query", {}).get("categorymembers", [])
        titles = [item.get("title", "") for item in members if item.get("title")]
        return titles, data.get("continue", {}).get("cmcontinue")

    def subcategories(self, category: str, limit: int = 50) -> list[str]:
        """Bir kategorinin alt kategorilerini döner (yalnızca ad alanı 14)."""
        data = self.query(
            {
                "list": "categorymembers",
                "cmtitle": category,
                "cmnamespace": "14",
                "cmtype": "subcat",
                "cmlimit": str(limit),
                "cmprop": "title",
            }
        )
        return [
            item["title"]
            for item in data.get("query", {}).get("categorymembers", [])
            if item.get("title")
        ]

    def pages(self, titles: list[str]) -> dict[str, dict[str, Any]]:
        """En fazla 10 başlık için ham wikitext + revision bilgisi."""
        if len(titles) > 10:
            raise ValueError("Tek istekte en fazla 10 başlık.")
        data = self.query(
            {
                "prop": "revisions|info",
                "titles": "|".join(titles),
                "rvprop": "ids|timestamp|content",
                "rvslots": "main",
                "redirects": "1",
            }
        )
        redirects = {
            item["from"]: item["to"]
            for item in data.get("query", {}).get("redirects", [])
            if item.get("from") and item.get("to")
        }
        result: dict[str, dict[str, Any]] = {}
        for page in data.get("query", {}).get("pages", []):
            if page.get("missing") or not page.get("title"):
                continue
            revisions = page.get("revisions") or []
            revision = revisions[0] if revisions else {}
            slot = (revision.get("slots") or {}).get("main") or {}
            text = slot.get("content") or slot.get("*") or revision.get("*") or ""
            result[page["title"]] = {
                "title": page["title"],
                "oldid": revision.get("revid"),
                "timestamp": revision.get("timestamp"),
                "text": text,
                "redirected_from": None,
            }
        for source, target in redirects.items():
            if source in result and target in result:
                result[source]["redirected_from"] = source
        return result
