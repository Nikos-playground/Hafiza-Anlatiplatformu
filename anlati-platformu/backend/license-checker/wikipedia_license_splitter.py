"""Vikipedi metin/medya lisansı ayırıcısı.

Metin lisansı, son düzenlenme tarihine göre belirlenir:
- 2023-06-07 sonrası -> CC-BY-SA-4.0
- 2023-06-07 öncesi  -> CC-BY-SA-3.0
İkisinde de license_verified: true.

Medya lisansı Wikimedia Commons API'sine AYRI sorguyla doğrulanır:
- public-domain / CC0                 -> onaylı
- CC-BY / CC-BY-SA                    -> onaylı, atıf zorunlu
- fair-use / belirsiz                 -> approval-queue/wikipedia-fair-use/

Bu modül tek başına ağ isteği yapmaz; Commons sorgusu yalnızca --confirm ile
çağrılan bir akış içinde çalışır.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from urllib.request import urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FAIR_USE_DIR = PROJECT_ROOT / "approval-queue" / "wikipedia-fair-use"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"

LICENSE_CUTOFF = date(2023, 6, 7)
TEXT_LICENSE_AFTER = "CC-BY-SA-4.0"
TEXT_LICENSE_BEFORE = "CC-BY-SA-3.0"

AUTO_MEDIA_LICENSES = frozenset({"public-domain", "CC0"})
ATTRIBUTION_MEDIA_LICENSES = frozenset({"CC-BY", "CC-BY-SA-3.0", "CC-BY-SA-4.0"})
QUEUE_MEDIA_LICENSES = frozenset({"fair-use", "belirsiz"})


@dataclass
class LicenseResult:
    license: str
    license_verified: bool
    attribution_required: bool
    queue_target: str | None = None


def parse_timestamp(value: Any) -> date | None:
    """MediaWiki zaman damgasını tarihe çevirir; ISO 8601'i de kabul eder."""
    if not value:
        return None
    text = str(value).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d", "%Y%m%d%H%M%S"):
        try:
            return datetime.strptime(text[: len(fmt) + 6], fmt).date()
        except ValueError:
            continue
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def classify_text_license(last_edited: Any) -> LicenseResult:
    """Son düzenlenme tarihine göre metin lisansını döndürür."""
    edited = parse_timestamp(last_edited)
    if edited is None:
        return LicenseResult(
            license="belirsiz",
            license_verified=False,
            attribution_required=True,
            queue_target="approval-queue/wikipedia-fair-use/",
        )
    license_value = (
        TEXT_LICENSE_AFTER if edited >= LICENSE_CUTOFF else TEXT_LICENSE_BEFORE
    )
    return LicenseResult(
        license=license_value,
        license_verified=True,
        attribution_required=True,
    )


def _normalize_commons_license(raw: Any) -> str:
    """Commons lisans etiketini proje enum'una indirger."""
    if raw is None:
        return "belirsiz"
    text = str(raw).lower()
    if "public domain" in text or "public-domain" in text or "pd-" in text:
        return "public-domain"
    if "cc0" in text or "cc-zero" in text:
        return "CC0"
    if "by-sa" in text:
        return "CC-BY-SA-4.0" if "4.0" in text else "CC-BY-SA-3.0"
    if "cc-by" in text or "cc by" in text or "by-" in text:
        return "CC-BY"
    if "fair use" in text or "fair-use" in text or "non-free" in text:
        return "fair-use"
    return "belirsiz"


def query_commons_license(file_title: str, timeout: int = 20) -> str:
    """Commons API'sine medya lisansı için ayrı sorgu atar.

    YALNIZCA --confirm ile çağrılan bir akış içinde kullanılmalıdır.
    """
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "iiprop": "extmetadata",
        "titles": file_title,
    }
    target = f"{COMMONS_API}?{urlencode(params)}"
    with urlopen(target, timeout=timeout) as response:
        payload = json.load(response)

    pages = payload.get("query", {}).get("pages", {})
    for page in pages.values():
        info_list = page.get("imageinfo") or []
        if not info_list:
            continue
        meta = info_list[0].get("extmetadata", {})
        raw = meta.get("LicenseShortName", {}).get("value")
        if raw is None:
            raw = meta.get("UsageTerms", {}).get("value")
        return _normalize_commons_license(raw)
    return "belirsiz"


def classify_media_license(license_value: str) -> LicenseResult:
    """Commons lisans sonucunu onay/atıf/kuyruk kategorisine ayırır."""
    if license_value in AUTO_MEDIA_LICENSES:
        return LicenseResult(
            license=license_value,
            license_verified=True,
            attribution_required=False,
        )
    if license_value in ATTRIBUTION_MEDIA_LICENSES:
        return LicenseResult(
            license=license_value,
            license_verified=True,
            attribution_required=True,
        )
    if license_value in QUEUE_MEDIA_LICENSES:
        return LicenseResult(
            license=license_value,
            license_verified=False,
            attribution_required=False,
            queue_target="approval-queue/wikipedia-fair-use/",
        )
    return LicenseResult(
        license="belirsiz",
        license_verified=False,
        attribution_required=False,
        queue_target="approval-queue/wikipedia-fair-use/",
    )


def to_fair_use_record(
    file_title: str, source_article: str, license_value: str, reason: str
) -> dict[str, Any]:
    """Kuyruğa yazılacak kaydı üretir; yayına uygun değildir."""
    return {
        "file_name": file_title,
        "source_article": source_article,
        "fair_use_reason": reason,
        "license": license_value,
        "status": "pending",
    }


def write_to_fair_use_queue(record: dict[str, Any], queued_at: str) -> Path:
    """Kaydı /approval-queue/wikipedia-fair-use/ altına yazar."""
    FAIR_USE_DIR.mkdir(parents=True, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in record["file_name"])
    path = FAIR_USE_DIR / f"{safe}-{queued_at.replace(':', '-')}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
