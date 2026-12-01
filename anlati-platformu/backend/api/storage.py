"""Geri bildirim depolama katmanı.

Varsayılan: ``backend/api/data/feedback.jsonl`` (yerel, eklemeye açık JSONL).
İsteğe bağlı PostgreSQL adaptörü yalnızca ``HAFIZA_PG_DSN`` (veya
``DATABASE_URL``) tanımlıysa devreye girer. Adaptör **tablo oluşturmaz**:
şema değişikliği ayrı onay gerektiği için yalnızca mevcut ``feedback``
tablosuna INSERT yapar. Bağlantı hatası yerel kaydı engellemez; hata kaydın
içinde tutulur.

Hiçbir kayıtta IP adresi, tarayıcı parmak izi veya kullanıcı kimliği yoktur.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RELATIVE = Path("backend") / "api" / "data"
FEEDBACK_FILENAME = "feedback.jsonl"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def feedback_path(*, root: Path = PROJECT_ROOT) -> Path:
    return Path(root) / DATA_RELATIVE / FEEDBACK_FILENAME


def _postgres_write(record: dict[str, Any]) -> dict[str, str]:
    """PostgreSQL'e yazar; DSN yoksa veya sürücü yoksa durumu bildirir."""
    dsn = os.environ.get("HAFIZA_PG_DSN") or os.environ.get("DATABASE_URL")
    if not dsn:
        return {"status": "devre-disi", "neden": "DSN tanımlı değil"}
    try:
        import psycopg  # type: ignore[import-not-found]
    except ImportError:
        return {"status": "hata", "neden": "psycopg kurulu değil"}

    sql = (
        "INSERT INTO feedback (id, created_at, clarity, progressive_access, comment, page) "
        "VALUES (%s, %s, %s, %s, %s, %s)"
    )
    params = (
        record["id"],
        record["created_at"],
        record["clarity"],
        record["progressive_access"],
        record["comment"],
        record["page"],
    )
    try:
        with psycopg.connect(dsn) as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
        return {"status": "yazildi"}
    except Exception as exc:  # PostgreSQL opsiyonel; yerel kayıt korunur.
        return {"status": "hata", "neden": type(exc).__name__}


def append_feedback(payload: dict[str, Any], *, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Tek geri bildirimi yerel depoya ekler ve kaydı döndürür."""
    target = feedback_path(root=root)
    target.parent.mkdir(parents=True, exist_ok=True)
    record: dict[str, Any] = {
        "id": uuid.uuid4().hex[:12],
        "created_at": now_iso(),
        "clarity": int(payload["clarity"]),
        "progressive_access": int(payload["progressive_access"]),
        "comment": str(payload.get("comment", "")),
        "page": str(payload.get("page", "/")),
        "consent": True,
    }
    record["postgres"] = _postgres_write(record)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def list_feedback(*, root: Path = PROJECT_ROOT) -> list[dict[str, Any]]:
    """Yerel depodaki tüm geçerli kayıtları döndürür (bozuk satırlar atlanır)."""
    target = feedback_path(root=root)
    if not target.exists():
        return []
    records: list[dict[str, Any]] = []
    for line in target.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            records.append(value)
    return records
