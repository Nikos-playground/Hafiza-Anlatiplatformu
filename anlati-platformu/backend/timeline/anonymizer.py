"""Anonim kayıt koruyucusu.

anonymized: true olan kayıtlarda şu alanlar "[anonim]" ile değiştirilir:
    actors, title, core_sentence, detail_sentences

İlkeler:
- Girdi hiçbir zaman değiştirilmez (deep copy).
- Aktör sayısı dahil kimlik ipucu sızdırılmaz: actors tek elemanlı liste olur.
- Maskeleme sonrası özgün kimlik değerlerinin çıktıda kalmadığı doğrulanır.
- anonymized: false olan kayıtlar olduğu gibi döner.
"""

from __future__ import annotations

import copy
import json
from typing import Any

ANONYM = "[anonim]"
IDENTITY_FIELDS = ("actors", "title", "core_sentence", "detail_sentences")


class IdentityLeak(RuntimeError):
    """Maskeleme sonrası kimlik bilgisi çıktıda kaldığında fırlatılır."""


def _original_identity_values(record: dict[str, Any]) -> list[str]:
    values: list[str] = []
    for field in IDENTITY_FIELDS:
        raw = record.get(field)
        items = raw if isinstance(raw, list) else [raw]
        for item in items:
            text = str(item).strip() if item is not None else ""
            if text and text != ANONYM:
                values.append(text)
    return values


def anonymize_record(
    record: dict[str, Any], *, force: bool = False, strict: bool = True
) -> dict[str, Any]:
    """Anonim kaydı maskeler; girdiyi değiştirmez."""
    result = copy.deepcopy(record)
    if not force and record.get("anonymized") is not True:
        return result

    original_values = _original_identity_values(record)
    result["anonymized"] = True
    result["actors"] = [ANONYM]
    result["title"] = ANONYM
    result["core_sentence"] = ANONYM
    result["detail_sentences"] = [ANONYM]

    if strict:
        serialized = json.dumps(result, ensure_ascii=False)
        leaked = [value for value in original_values if value in serialized]
        if leaked:
            raise IdentityLeak(
                "Anonim kayıtta kimlik bilgisi sızıntısı: "
                + ", ".join(sorted(set(leaked))[:3])
            )
    return result


def anonymize_records(
    records: list[dict[str, Any]], *, strict: bool = True
) -> list[dict[str, Any]]:
    """Kayıt listesini tek seferde maskeler."""
    return [anonymize_record(record, strict=strict) for record in records]


def ensure_public_safe(record: dict[str, Any]) -> dict[str, Any]:
    """Yayın öncesi son güvenlik katmanı: anonimse mutlaka maskeler."""
    return anonymize_record(record, force=record.get("anonymized") is True)
