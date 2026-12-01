"""Benzerlik skoru.

Ağırlıklar:
    aynı yer            +0.3
    tarih yakınlığı <50 +0.2
    ortak aktör         +0.3
    aynı disiplin       +0.2
Eşik: 0.6 (dahil).

Anonim kayıtlarda aktör alanı kimlik bilgisi sayılır; bu yüzden aktör
karşılaştırması atlanır ve skor buna göre hesaplanır. Bu, anonimliğin
korunması için gereken kasten yapılmış bir kısıtlamadır.
"""

from __future__ import annotations

from typing import Any

from .sorter import parse_begin

WEIGHT_SAME_PLACE = 0.3
WEIGHT_NEAR_DATE = 0.2
WEIGHT_COMMON_ACTOR = 0.3
WEIGHT_SAME_DISCIPLINE = 0.2
THRESHOLD = 0.6
YEAR_WINDOW = 50

ANONYM_MARKER = "[anonim]"


def _normalized_text(value: Any) -> str:
    return str(value).strip().casefold() if value is not None else ""


def _actors(record: dict[str, Any]) -> set[str]:
    raw = record.get("actors") or []
    if isinstance(raw, str):
        raw = [raw]
    return {
        normalized
        for item in raw
        if (normalized := _normalized_text(item))
        and normalized != ANONYM_MARKER.casefold()
    }


def similarity_score(a: dict[str, Any], b: dict[str, Any]) -> float:
    """İki kayıt için 0.0–1.0 arası benzerlik skoru döndürür."""
    score = 0.0

    place_a, place_b = _normalized_text(a.get("place")), _normalized_text(b.get("place"))
    if place_a and place_a == place_b:
        score += WEIGHT_SAME_PLACE

    year_a = parse_begin((a.get("time_span") or {}).get("begin"))
    year_b = parse_begin((b.get("time_span") or {}).get("begin"))
    if year_a is not None and year_b is not None and abs(year_a - year_b) < YEAR_WINDOW:
        score += WEIGHT_NEAR_DATE

    if not a.get("anonymized") and not b.get("anonymized"):
        if _actors(a) & _actors(b):
            score += WEIGHT_COMMON_ACTOR

    discipline_a = _normalized_text(a.get("discipline"))
    discipline_b = _normalized_text(b.get("discipline"))
    if discipline_a and discipline_a == discipline_b:
        score += WEIGHT_SAME_DISCIPLINE

    return round(score, 2)


def is_similar(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Skor eşiğe ulaştıysa True döner (karar değil, sınıflamadır)."""
    return similarity_score(a, b) >= THRESHOLD
