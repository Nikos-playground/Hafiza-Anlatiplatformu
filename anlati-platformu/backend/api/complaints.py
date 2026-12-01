"""Telif şikayeti kuyruğu (GÖREV 12).

Şikayetler `approval-queue/complaints/` altına `pending` olarak yazılır.
Bu modül hukuki karar, kaldırma veya yayın kararı vermez.
"""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path
from typing import Any

from . import storage

PROJECT_ROOT = Path(__file__).resolve().parents[2]
COMPLAINTS_RELATIVE = Path("approval-queue") / "complaints"


def _safe_token(value: str) -> str:
    token = re.sub(r"[^A-Za-z0-9_-]+", "-", str(value)).strip("-").lower()
    return token[:48] or "sikayet"


def complaints_dir(*, root: Path = PROJECT_ROOT) -> Path:
    return Path(root) / COMPLAINTS_RELATIVE


def append_complaint(payload: dict[str, Any], *, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    complaint_id = f"cmp-{uuid.uuid4().hex[:12]}"
    record = {
        "id": complaint_id,
        "status": "pending",
        "created_at": storage.now_iso(),
        "complainant_name": str(payload.get("complainant_name", "")).strip(),
        "complainant_email": str(payload.get("complainant_email", "")).strip(),
        "relation": str(payload.get("relation", "")).strip(),
        "target": str(payload.get("target", "")).strip(),
        "complaint_type": str(payload.get("complaint_type", "diger")).strip(),
        "description": str(payload.get("description", "")).strip(),
        "original_work_url": (str(payload.get("original_work_url") or "").strip() or None),
        "good_faith": True,
        "authority": True,
        "consent": True,
    }
    directory = complaints_dir(root=root)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{record['created_at'][:10]}-{_safe_token(record['complaint_type'])}-{complaint_id}.json"
    path = directory / filename
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    record["queue_path"] = path.relative_to(Path(root)).as_posix()
    return record
