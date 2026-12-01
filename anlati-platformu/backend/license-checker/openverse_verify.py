"""Openverse görsel/işitsel medya lisansı doğrulama.

Medya lisansı metin lisansından AYRI değerlendirilir. Bu modül:
- görsel (image) ve işitsel (audio) kayıtları kabul eder,
- lisansı rules.yaml kurallarına göre sınıflar,
- belirsiz/adil kullanım kayıtlarını onay kuyruğuna yönlendirir,
- --confirm olmadan dış API'ye istek yapmaz.

Hiçbir durumda otomatik yayın yapılmaz.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUEUE_DIR = PROJECT_ROOT / "approval-queue"
OPENVERSE_IMAGES = "https://api.openverse.org/v1/images/"
OPENVERSE_AUDIO = "https://api.openverse.org/v1/audio/"

SUPPORTED_MEDIA = frozenset({"image", "audio"})
ATTRIBUTION_REQUIRED = frozenset({"CC-BY", "CC-BY-SA-3.0", "CC-BY-SA-4.0"})
AUTO_LICENSES = frozenset({"public-domain", "CC0"})
QUEUE_LICENSES = frozenset({"fair-use", "belirsiz"})


@dataclass
class VerificationResult:
    media_type: str
    license: str
    license_verified: bool
    attribution_required: bool
    decision: str
    queue_target: str | None = None
    source_url: str = ""


def normalize_license(raw: Any) -> str:
    if raw is None:
        return "belirsiz"
    text = str(raw).lower().replace("_", "-")
    if "public domain" in text or text in {"pd", "public-domain"}:
        return "public-domain"
    if "cc0" in text or "cc-zero" in text:
        return "CC0"
    if "by-sa" in text:
        return "CC-BY-SA-4.0" if "4.0" in text else "CC-BY-SA-3.0"
    if "cc-by" in text or "cc by" in text:
        return "CC-BY"
    if "fair use" in text or "non-free" in text:
        return "fair-use"
    return "belirsiz"


def verify_media(media_type: str, raw: dict[str, Any]) -> VerificationResult:
    """Medya kaydını lisans açısından doğrular; ağ isteği yapmaz."""
    if media_type not in SUPPORTED_MEDIA:
        raise ValueError(f"Desteklenmeyen medya türü: {media_type}")

    license_value = normalize_license(
        raw.get("license") or raw.get("license_type") or raw.get("rights")
    )
    source_url = str(raw.get("url") or raw.get("source_url") or raw.get("foreign_landing_url") or "")

    if license_value in AUTO_LICENSES:
        return VerificationResult(
            media_type, license_value, True, False, "auto", source_url=source_url
        )
    if license_value in ATTRIBUTION_REQUIRED:
        return VerificationResult(
            media_type, license_value, True, True, "auto", source_url=source_url
        )
    return VerificationResult(
        media_type,
        license_value,
        False,
        False,
        "queue",
        queue_target="approval-queue/",
        source_url=source_url,
    )


def fetch_metadata(media_type: str, query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Openverse API'sinden medya metadata'sı çeker.

    YALNIZCA --confirm ile çağrılan akış içinde kullanılmalıdır.
    """
    base = OPENVERSE_IMAGES if media_type == "image" else OPENVERSE_AUDIO
    target = f"{base}?{urlencode({'q': query, 'page_size': limit})}"
    with urlopen(target, timeout=20) as response:
        payload = json.load(response)
    return payload.get("results", [])[:limit]


def queue_media(record: dict[str, Any], record_id: str) -> Path:
    """Belirsiz lisanslı medyayı genel onay kuyruğuna yazar."""
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    path = QUEUE_DIR / f"{record_id}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Openverse medya lisansı doğrulama")
    parser.add_argument("--media-type", choices=sorted(SUPPORTED_MEDIA), default="image")
    parser.add_argument("--query", default="", help="Arama sorgusu")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="Openverse API'sine istek yapılmasını onaylar. Bu olmadan çıkılır.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.confirm:
        print("İşlem iptal: API isteği için --confirm bayrağı gereklidir.")
        return 2
    results = fetch_metadata(args.media_type, args.query, args.limit)
    for raw in results:
        verdict = verify_media(args.media_type, raw)
        print(
            f"{verdict.source_url} | lisans={verdict.license} | "
            f"karar={verdict.decision} | atif={verdict.attribution_required}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
