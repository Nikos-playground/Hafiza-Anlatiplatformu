"""FSEK 70 yıl kuralı kontrolü (Türkiye).

Kural (rules.yaml):
    protection_years_after_death: 70
    reference: "Creative Commons Türkiye Kamu Malı Rehberi"

Hesaplama: koruma, ölümü takip eden yılın 1 Ocak'ında başlar ve 70 yıl sürer.
Dolayısıyla kamu malı, `referans_yil > olum_yili + 70` olduğunda oluşur.
Örnek: 1950'de ölen yazar -> 1951..2020 koruma -> 2021'den itibaren kamu malı.

Ölüm yılı bilinmiyorsa (anonim/kurumsal yazar) karar VERİLMEZ; kayıt
"belirsiz" olarak onay kuyruğuna yönlendirilir. Bu modül dış veri çekmez.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

from .scanner import load_rules

QUEUE_TARGET = "approval-queue/"


@dataclass
class FsekResult:
    license: str
    license_verified: bool
    public_domain: bool
    protection_years: int
    reference: str
    reason: str
    queue_target: str | None = None


def _years(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        year = int(value)
    except (TypeError, ValueError):
        return None
    return year if 1000 <= year <= 9999 else None


def check_fsek(
    author_death_years: Any,
    reference_year: int | None = None,
    rules: dict[str, Any] | None = None,
) -> FsekResult:
    """Ölüm yılı/yıllarına göre FSEK kamu malı durumunu döndürür.

    Birden fazla yazar varsa en geç ölüm yılı esas alınır.
    """
    rules = rules or load_rules()
    config = rules.get("fsek", {}) if isinstance(rules, dict) else {}
    years = config.get("protection_years_after_death", 70)
    years = years if isinstance(years, int) else 70
    reference = str(
        config.get("reference", "Creative Commons Türkiye Kamu Malı Rehberi")
    )
    ref_year = reference_year or date.today().year

    if isinstance(author_death_years, (list, tuple, set)):
        parsed = [value for value in (_years(item) for item in author_death_years) if value]
    else:
        parsed = [value] if (value := _years(author_death_years)) else []

    if not parsed:
        return FsekResult(
            license="belirsiz",
            license_verified=False,
            public_domain=False,
            protection_years=years,
            reference=reference,
            reason="Ölüm yılı bilinmiyor; FSEK kararı verilmedi.",
            queue_target=QUEUE_TARGET,
        )

    last_death = max(parsed)
    elapsed = ref_year - last_death
    if elapsed > years:
        return FsekResult(
            license="public-domain",
            license_verified=True,
            public_domain=True,
            protection_years=years,
            reference=reference,
            reason=f"Son ölüm {last_death}; {years} yıllık koruma süresi dolmuş.",
        )

    return FsekResult(
        license="belirsiz",
        license_verified=False,
        public_domain=False,
        protection_years=years,
        reference=reference,
        reason=(
            f"Son ölüm {last_death}; koruma süresi dolmadı "
            f"(geçen {elapsed} yıl / {years} yıl)."
        ),
        queue_target=QUEUE_TARGET,
    )


def check_fsek_from_record(record: dict[str, Any], **kwargs: Any) -> FsekResult:
    """Olay kaydındaki yazar ölüm yılı alanlarından kontrol yapar."""
    years = record.get("author_death_years")
    if years is None:
        years = record.get("author_death_year")
    return check_fsek(years, **kwargs)
