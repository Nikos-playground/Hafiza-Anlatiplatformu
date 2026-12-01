"""Basit dosya tabanlı rol tanımları (GÖREV 11).

Auth yoktur; roller katkı sürecinin sorumluluk sınırlarını belgeler.
API'de rol değeri yalnızca bilinen rollere normalize edilir.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROLES_PATH = PROJECT_ROOT / "backend" / "data" / "roles.json"
DEFAULT_ROLE = "katkici"


def load_roles(*, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    path = Path(root) / "backend" / "data" / "roles.json"
    if not path.exists():
        return {"roles": {DEFAULT_ROLE: {"label": "Katkıcı", "can": ["suggestion:create"], "cannot": []}}}
    return json.loads(path.read_text(encoding="utf-8"))


def known_roles(*, root: Path = PROJECT_ROOT) -> list[str]:
    roles = load_roles(root=root).get("roles", {})
    return list(roles.keys()) if isinstance(roles, dict) else [DEFAULT_ROLE]


def normalize_role(value: str | None, *, root: Path = PROJECT_ROOT) -> str:
    candidate = str(value or DEFAULT_ROLE).strip().lower()
    return candidate if candidate in known_roles(root=root) else DEFAULT_ROLE
