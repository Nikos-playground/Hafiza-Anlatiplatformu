"""Anonim popülerlik sayacı (yerel, eklemeye açık JSONL).

Kayıt alanları tam olarak: record_id, event, installation_id, time_bucket.
IP adresi, arama sorgusu, kullanıcı adı, cihaz adı ve konum ne istekte ne de
depoda tutulur. Aynı kurulum aynı kayıt/olay/saat dilimini ikinci kez
gönderdiğinde sayaç ikiye katlanmaz. Opt-out tamamen istemcidedir; kapalıyken
bu uç noktaya istek yapılmaz.
"""

from __future__ import annotations

import json
import threading
from collections import defaultdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_RELATIVE = Path("backend") / "api" / "data"
POPULARITY_FILENAME = "popularity.jsonl"

PRIVACY_NOTE = (
    "Yalnızca kayıt kimliği, olay türü, rastgele kurulum kimliği ve saat "
    "hassasiyetinde zaman dilimi saklanır. IP, arama metni, kimlik, cihaz adı "
    "ve konum toplanmaz. Varsayılan kapalıdır; Hukuki panelinden açık rıza "
    "verilmeden hiçbir istek yapılmaz, rıza geri çekilebilir."
)

_LOCK = threading.Lock()
_SEEN: dict[Path, set[tuple[str, str, str, str]]] = {}


def popularity_path(*, root: Path = PROJECT_ROOT) -> Path:
    return Path(root) / DATA_RELATIVE / POPULARITY_FILENAME


def _read_events(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    events: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and all(
            key in value for key in ("record_id", "event", "installation_id", "time_bucket")
        ):
            events.append(value)
    return events


def _seen_set(path: Path) -> set[tuple[str, str, str, str]]:
    if path not in _SEEN:
        _SEEN[path] = {
            (
                str(event["record_id"]),
                str(event["event"]),
                str(event["installation_id"]),
                str(event["time_bucket"]),
            )
            for event in _read_events(path)
        }
    return _SEEN[path]


def append_event(payload: dict[str, Any], *, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Tek olayı yazar; aynı dörtlü tekrar gelirse yazmaz."""
    target = popularity_path(root=root)
    key = (
        str(payload["record_id"]),
        str(payload["event"]),
        str(payload["installation_id"]),
        str(payload["time_bucket"]),
    )
    with _LOCK:
        seen = _seen_set(target)
        if key in seen:
            return {"status": "yinelenen", "recorded": False}
        record = {
            "record_id": key[0],
            "event": key[1],
            "installation_id": key[2],
            "time_bucket": key[3],
        }
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        seen.add(key)
    return {"status": "kaydedildi", "recorded": True}


def summarize(*, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Kayıt başına olay sayılarını döndürür; kişisel dörtlü dışa çıkmaz."""
    counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for event in _read_events(popularity_path(root=root)):
        counts[str(event["record_id"])][str(event["event"])] += 1
    result = {record_id: dict(events) for record_id, events in counts.items()}
    return {
        "counts": result,
        "total": sum(sum(events.values()) for events in result.values()),
        "privacy_note": PRIVACY_NOTE,
    }
