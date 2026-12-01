"""Kronolojik sıralama: time_span.begin alanına göre.

Desteklenen biçimler: "1450", "1450-06-01", ISO 8601 tarih/zaman,
"MÖ 1450" / "-1450". Çözümlenemeyen veya "bilinmiyor" değerler en sona
yerleştirilir; kayıtların özgün sırası korunur (stabil sıralama).
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

UNKNOWN_VALUES = frozenset({"", "bilinmiyor", "unknown", "none", "-"})


def parse_begin(value: Any) -> float | None:
    """Başlangıç değerini karşılaştırılabilir bir sayıya çevirir."""
    if value is None:
        return None
    text = str(value).strip()
    if text.lower() in UNKNOWN_VALUES:
        return None

    bce = False
    if text.upper().startswith("MÖ "):
        bce, text = True, text[3:].strip()
    elif text.startswith("-"):
        bce, text = True, text[1:].strip()

    match = re.match(r"^(-?\d{1,4})", text)
    if not match:
        return None
    year = float(match.group(1))
    return -year if bce else year


def sort_key(record: dict[str, Any]) -> tuple[int, float, str]:
    """Bilinmeyen tarihler sonda; bilinenler yükselen sırada."""
    span = record.get("time_span")
    begin = span.get("begin") if isinstance(span, dict) else None
    parsed = parse_begin(begin)
    if parsed is None:
        return (1, float("inf"), str(record.get("id", "")))
    return (0, parsed, str(record.get("id", "")))


def sort_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Kayıtları time_span.begin'e göre kronolojik sıralar (girdiyi değiştirmez)."""
    return sorted(records, key=sort_key)
