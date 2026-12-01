"""Öneri kuyruğu depolaması (GÖREV 11).

Öneriler doğrudan yayınlanmaz; ``approval-queue/suggestions/`` altına
``status: pending`` olarak yazılır. IP/e-posta/ad gibi kimlik alanları saklanmaz.
"""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path
from typing import Any

from . import storage
from .roles import normalize_role

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SUGGESTIONS_RELATIVE = Path("approval-queue") / "suggestions"
ALLOWED_TYPES = {"duzeltme", "yeni-kayit", "kaynak", "erisimlilik", "diger"}


def _safe_token(value: str) -> str:
    token = re.sub(r"[^A-Za-z0-9_-]+", "-", str(value)).strip("-").lower()
    return token[:48] or "oneri"


def suggestions_dir(*, root: Path = PROJECT_ROOT) -> Path:
    return Path(root) / SUGGESTIONS_RELATIVE


def normalize_type(value: str | None) -> str:
    candidate = str(value or "diger").strip().lower()
    return candidate if candidate in ALLOWED_TYPES else "diger"


def append_suggestion(payload: dict[str, Any], *, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    suggestion_id = f"sug-{uuid.uuid4().hex[:12]}"
    record = {
        "id": suggestion_id,
        "status": "pending",
        "created_at": storage.now_iso(),
        "suggestion_type": normalize_type(payload.get("suggestion_type")),
        "title": str(payload.get("title", "")).strip(),
        "summary": str(payload.get("summary", "")).strip(),
        "related_record_id": str(payload.get("related_record_id", "")).strip() or None,
        "role": normalize_role(payload.get("role"), root=root),
        "consent": True,
        "page": str(payload.get("page", "/")).strip() or "/",
    }
    directory = suggestions_dir(root=root)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{record['created_at'][:10]}-{_safe_token(record['suggestion_type'])}-{suggestion_id}.json"
    path = directory / filename
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    record["queue_path"] = path.relative_to(Path(root)).as_posix()
    return record


def list_suggestions(*, root: Path = PROJECT_ROOT) -> list[dict[str, Any]]:
    directory = suggestions_dir(root=root)
    if not directory.exists():
        return []
    items: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict):
            data.setdefault("queue_path", path.relative_to(Path(root)).as_posix())
            items.append(data)
    return items
