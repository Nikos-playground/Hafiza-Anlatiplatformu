"""Referans listesi üretimi.

Kurallar:
1. Referanslar otomatik hesaplanır AMA yayına alınmadan önce onay kuyruğuna
   düşürülür. Bu modül doğrudan yayın alanına yazmaz.
2. Anonim kayıtlar maskelenerek işlenir; kimlik bilgisi sızdırılmaz.
3. Benzer olay referansları iki ayrı listede sunulur:
      "Benzer Olaylar"   -> type E5_Event olan kayıtlar
      "İlgili Kavramlar" -> diğer tipler (E39_Actor, E53_Place, E55_Type,
                            NarrativeUnit)

Onay, GÖREV 4'teki queue_manager approve komutuyla verilir; burada otomatik
onay yoktur.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .anonymizer import anonymize_record
from .similarity import is_similar, similarity_score

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUEUE_DIR = PROJECT_ROOT / "approval-queue"

SIMILAR_EVENTS_LABEL = "Benzer Olaylar"
RELATED_CONCEPTS_LABEL = "İlgili Kavramlar"
EVENT_TYPE = "E5_Event"


def build_references(
    record: dict[str, Any],
    candidates: list[dict[str, Any]],
    *,
    limit: int | None = None,
) -> dict[str, Any]:
    """Tek kayıt için iki listeli referans önerisi üretir (kuyruğa yazmaz)."""
    safe_record = anonymize_record(record)
    scored: list[tuple[float, dict[str, Any]]] = []

    for candidate in candidates:
        if candidate.get("id") == record.get("id"):
            continue
        safe_candidate = anonymize_record(candidate)
        score = similarity_score(safe_record, safe_candidate)
        if is_similar(safe_record, safe_candidate):
            scored.append((score, safe_candidate))

    scored.sort(key=lambda item: (-item[0], str(item[1].get("id", ""))))
    if limit is not None:
        scored = scored[:limit]

    similar_events: list[dict[str, Any]] = []
    related_concepts: list[dict[str, Any]] = []
    for score, candidate in scored:
        entry = {
            "id": candidate.get("id"),
            "title": candidate.get("title"),
            "score": score,
        }
        if candidate.get("type") == EVENT_TYPE:
            similar_events.append(entry)
        else:
            related_concepts.append(entry)

    return {
        "record_id": record.get("id"),
        "status": "pending",
        SIMILAR_EVENTS_LABEL: similar_events,
        RELATED_CONCEPTS_LABEL: related_concepts,
    }


def build_reference_payloads(
    records: list[dict[str, Any]], *, limit: int | None = None
) -> list[dict[str, Any]]:
    """Tüm kayıtlar için referans önerileri üretir."""
    return [build_references(record, records, limit=limit) for record in records]


def queue_reference(payload: dict[str, Any]) -> Path:
    """Referans önerisini onay kuyruğuna yazar; yayınlamaz."""
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    record_id = str(payload.get("record_id", "bilinmeyen"))
    safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in record_id)
    path = QUEUE_DIR / f"refs-{safe_id}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def queue_references(payloads: list[dict[str, Any]]) -> list[Path]:
    """Tüm önerileri kuyruğa yazar ve yazılan yolları döndürür."""
    return [queue_reference(payload) for payload in payloads]
