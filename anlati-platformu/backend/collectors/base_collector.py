"""Toplayıcılar için ortak arayüz.

Kurallar:
- Veri çekme yalnızca --confirm bayrağıyla başlar.
- Her kayıtta source_url, license, collected_at, language zorunludur.
- Belirsiz/adil kullanım lisansı -> approval-queue/
- Türkçe olmayan kaynak -> approval-queue/tr-disi/
- Her çalışma sonunda docs/collection-reports/ altına rapor yazılır.

Bu modül tek başına ağ isteği yapmaz; fetch() yalnızca onaylı çalışmada çağrılır.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APPROVAL_DIR = PROJECT_ROOT / "approval-queue"
TR_DISI_DIR = APPROVAL_DIR / "tr-disi"
REPORT_DIR = PROJECT_ROOT / "docs" / "collection-reports"
OUTPUT_DIR = PROJECT_ROOT / "backend" / "collectors" / "output"

AUTO_LICENSES = frozenset(
    {"public-domain", "CC0", "CC-BY", "CC-BY-SA-3.0", "CC-BY-SA-4.0"}
)
AMBIGUOUS_LICENSES = frozenset({"fair-use", "belirsiz"})

LICENSE_ALIASES = {
    "public domain": "public-domain",
    "public-domain": "public-domain",
    "pd": "public-domain",
    "cc0": "CC0",
    "cc-zero": "CC0",
    "cc by": "CC-BY",
    "cc-by": "CC-BY",
    "cc by 4.0": "CC-BY",
    "cc-by-4.0": "CC-BY",
    "cc by-sa": "CC-BY-SA-3.0",
    "cc-by-sa": "CC-BY-SA-3.0",
    "cc by-sa 3.0": "CC-BY-SA-3.0",
    "cc-by-sa-3.0": "CC-BY-SA-3.0",
    "cc by-sa 4.0": "CC-BY-SA-4.0",
    "cc-by-sa-4.0": "CC-BY-SA-4.0",
    "fair use": "fair-use",
    "fair-use": "fair-use",
}

TR_LANGUAGE_TOKENS = frozenset({"tr", "tur", "türkçe", "turkce", "turkish"})

USER_AGENT = (
    "HafizaCollector/0.1 "
    "(non-commercial local educational archive; contact: hafiza-local-project)"
)


def utc_now() -> str:
    """ISO 8601 UTC zaman damgası."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def normalize_license(raw: Any) -> str:
    """Kaynak lisans metnini proje enum'una çevirir; bilinmiyorsa belirsiz."""
    if raw is None:
        return "belirsiz"
    text = str(raw).strip().lower().replace("_", "-")
    if text in LICENSE_ALIASES:
        return LICENSE_ALIASES[text]
    for alias, canonical in LICENSE_ALIASES.items():
        if alias in text:
            return canonical
    return "belirsiz"


def normalize_language(raw: Any) -> str:
    """Türkçe değilse 'other' döner; yabancı kaynak onay kuyruğuna gider."""
    if raw is None:
        return "other"
    text = str(raw).strip().lower()
    return "tr" if text in TR_LANGUAGE_TOKENS else "other"


def pick(raw: dict[str, Any], *keys: str, default: Any = "") -> Any:
    """İlk dolu alanı döndürür."""
    for key in keys:
        value = raw.get(key)
        if value not in (None, "", []):
            return value
    return default


def make_id(source: str, source_url: str) -> str:
    digest = hashlib.sha1(source_url.encode("utf-8")).hexdigest()[:12]
    return f"{source}-{digest}"


def fetch_json(url: str, params: dict[str, Any]) -> Any:
    """Yalnızca --confirm ile çağrılan fetch() içinden kullanılır."""
    target = f"{url}?{urlencode(params)}"
    request = Request(
        target,
        headers={"User-Agent": USER_AGENT, "Api-User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    with urlopen(request, timeout=20) as response:
        return json.load(response)


@dataclass
class CollectionResult:
    collector: str
    accepted: list[str] = field(default_factory=list)
    ambiguous_license: list[str] = field(default_factory=list)
    foreign_language: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)


class BaseCollector(ABC):
    """Tüm toplayıcıların ortak davranışı."""

    name = "base"

    def __init__(self, confirm: bool = False) -> None:
        self.confirm = confirm
        self.result = CollectionResult(self.name)

    @classmethod
    def add_arguments(cls, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Veri çekmeyi onaylar. Bu bayrak olmadan hiçbir isteği yapılmaz.",
        )
        parser.add_argument("--query", default="", help="Arama sorgusu.")
        parser.add_argument("--limit", type=int, default=10, help="En fazla kayıt sayısı.")

    @abstractmethod
    def fetch(self, query: str, limit: int) -> list[dict[str, Any]]:
        """Ham kayıtları döndürür. Yalnızca --confirm ile çağrılır."""

    @abstractmethod
    def normalize(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Ham kaydı kanonik olay kaydına çevirir."""

    def build_record(
        self,
        *,
        source_url: Any,
        raw_license: Any,
        raw_language: Any,
        title: Any,
        **extra: Any,
    ) -> dict[str, Any]:
        """Zorunlu alanları doldurur; lisans ve dili etiketler."""
        if not source_url:
            raise ValueError("source_url zorunlu")

        license_value = normalize_license(raw_license)
        language = normalize_language(raw_language)
        verified = raw_license is not None and license_value in AUTO_LICENSES
        headline = str(title).strip() if title else "Başlıksız kayıt"

        record: dict[str, Any] = {
            "id": make_id(self.name, str(source_url)),
            "type": "E5_Event",
            "title": headline,
            "time_span": {"begin": "bilinmiyor", "end": "bilinmiyor"},
            "actors": [],
            "place": "",
            "discipline": "tarih",
            "core_sentence": headline[:400],
            "detail_sentences": [],
            "references": [],
            "source_url": str(source_url),
            "license": license_value,
            "license_verified": bool(verified),
            "anonymized": True,
            "collected_at": utc_now(),
            "language": language,
            "attribution_text": f"Toplayıcı: {self.name}; kaynak: {source_url}",
        }
        record.update(extra)
        return record

    def route(self, record: dict[str, Any]) -> Path:
        """Kaydı lisans/dil kuralına göre yazar.

        Önce lisans kontrolü yapılır: belirsiz lisans, yabancı dil kuralından
        önce gelir ve doğrudan approval-queue/ altına gider.
        """
        record_id = str(record["id"])

        if record["license"] in AMBIGUOUS_LICENSES or not record["license_verified"]:
            target_dir = APPROVAL_DIR
            bucket = self.result.ambiguous_license
        elif record["language"] == "other":
            target_dir = TR_DISI_DIR
            bucket = self.result.foreign_language
        else:
            target_dir = OUTPUT_DIR / self.name
            bucket = self.result.accepted

        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / f"{record_id}.json"
        path.write_text(
            json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        bucket.append(record_id)
        return path

    def write_report(self) -> Path:
        """Toplama raporunu docs/collection-reports/ altına yazar."""
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        payload = {
            "collector": self.name,
            "collected_at": utc_now(),
            "confirmed": self.confirm,
            "counts": {
                "accepted": len(self.result.accepted),
                "ambiguous_license": len(self.result.ambiguous_license),
                "foreign_language": len(self.result.foreign_language),
                "failures": len(self.result.failures),
            },
            "accepted": self.result.accepted,
            "ambiguous_license": self.result.ambiguous_license,
            "foreign_language": self.result.foreign_language,
            "failures": self.result.failures,
        }
        stamp = utc_now().replace(":", "-")
        path = REPORT_DIR / f"{self.name}-{stamp}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def run(self, query: str, limit: int) -> int:
        """Onay sonrası toplama, yönlendirme ve raporlama akışı."""
        raw_items: list[dict[str, Any]] = []
        try:
            raw_items = self.fetch(query, limit)
        except Exception as exc:  # hata rapora yazılır; yayın yapılmaz
            self.result.failures.append(f"fetch: {exc}")

        for raw in raw_items:
            try:
                self.route(self.normalize(raw))
            except Exception as exc:
                self.result.failures.append(f"normalize/route: {exc}")

        report = self.write_report()
        print(f"Toplayıcı: {self.name}")
        print(f"Rapor: {report}")
        print(f"Kabul: {len(self.result.accepted)}")
        print(f"Lisans kuyruğu: {len(self.result.ambiguous_license)}")
        print(f"Yabancı dil kuyruğu: {len(self.result.foreign_language)}")
        print(f"Hata: {len(self.result.failures)}")
        return 0

    @classmethod
    def main(cls, argv: list[str] | None = None) -> int:
        """CLI giriş noktası: --confirm olmadan çalışmaz."""
        parser = argparse.ArgumentParser(description=f"{cls.name} toplayıcısı")
        cls.add_arguments(parser)
        args = parser.parse_args(argv)

        if not args.confirm:
            print("İşlem iptal: veri çekmek için --confirm bayrağı gereklidir.")
            return 2

        return cls(confirm=True).run(args.query, args.limit)
