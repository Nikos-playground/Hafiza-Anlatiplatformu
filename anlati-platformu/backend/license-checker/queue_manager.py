"""Genel onay kuyruğu yöneticisi.

Kuyruk kökü: approval-queue/ (alt dizinler: wikipedia-fair-use/, tr-disi/)
Her kayıt için gösterilen alanlar: dosya adı, kaynak madde, adil kullanım
gerekçesi, lisans.

CLI:
    list
    approve <id>
    reject <id> --reason "..."

Onaylanan kayıtlar backend/data-model/approved/ altına taşınır;
reddedilenler docs/rejections/ altına gerekçeyle yazılır.
Onay/ret kullanıcı kararıdır; modül otomatik karar vermez.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUEUE_ROOT = PROJECT_ROOT / "approval-queue"
APPROVED_DIR = PROJECT_ROOT / "backend" / "data-model" / "approved"
REJECTIONS_DIR = PROJECT_ROOT / "docs" / "rejections"

DISPLAY_FIELDS = (
    ("file_name", "dosya"),
    ("source_article", "kaynak madde"),
    ("fair_use_reason", "gerekçe"),
    ("license", "lisans"),
)


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _queue_paths() -> list[Path]:
    if not QUEUE_ROOT.exists():
        return []
    return sorted(QUEUE_ROOT.rglob("*.json"))


def _record_id(path: Path) -> str:
    return path.relative_to(QUEUE_ROOT).with_suffix("").as_posix()


def list_records() -> list[dict[str, Any]]:
    """Kuyruktaki tüm kayıtları kimlikleriyle döndürür."""
    records: list[dict[str, Any]] = []
    for path in _queue_paths():
        try:
            data = _read(path)
        except (json.JSONDecodeError, OSError):
            continue
        item = {"id": _record_id(path), "queue": path.parent.relative_to(QUEUE_ROOT).as_posix() or "."}
        item.update({key: str(data.get(key, "")) for key, _ in DISPLAY_FIELDS})
        records.append(item)
    return records


def print_records(records: list[dict[str, Any]]) -> None:
    if not records:
        print("Kuyruk boş.")
        return
    for rec in records:
        details = " | ".join(
            f"{label}={rec[key] or '-'}" for key, label in DISPLAY_FIELDS
        )
        print(f"[{rec['id']}] ({rec['queue']}) {details}")


def find_record(record_id: str) -> Path:
    """Kimliğe göre kuyruk dosyasını bulur; birden fazla eşleşmeyi reddeder."""
    matches = [path for path in _queue_paths() if _record_id(path) == record_id]
    if not matches:
        matches = [path for path in _queue_paths() if path.stem == record_id]
    if not matches:
        raise FileNotFoundError(f"Kuyrukta kayıt bulunamadı: {record_id}")
    if len(matches) > 1:
        ids = ", ".join(_record_id(path) for path in matches)
        raise ValueError(f"Kimlik belirsiz; şunlardan birini kullan: {ids}")
    return matches[0]


def approve(record_id: str) -> Path:
    """Kaydı onaylanmış şemalar dizinine taşır."""
    path = find_record(record_id)
    data = _read(path)
    data["status"] = "approved"
    APPROVED_DIR.mkdir(parents=True, exist_ok=True)
    target = APPROVED_DIR / f"{path.stem}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    path.unlink()
    return target


def reject(record_id: str, reason: str) -> Path:
    """Kaydı gerekçesiyle reddedilenler dizinine taşır."""
    if not reason.strip():
        raise ValueError("Ret için --reason zorunludur")
    path = find_record(record_id)
    data = _read(path)
    data["status"] = "rejected"
    data["rejection_reason"] = reason.strip()
    REJECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    target = REJECTIONS_DIR / f"{path.stem}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    path.unlink()
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Genel onay kuyruğu")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="Kuyruktaki kayıtları listeler")
    ap = sub.add_parser("approve", help="Kaydı onaylar")
    ap.add_argument("id")
    rj = sub.add_parser("reject", help="Kaydı gerekçeyle reddeder")
    rj.add_argument("id")
    rj.add_argument("--reason", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "list":
            print_records(list_records())
            return 0
        if args.command == "approve":
            print(f"Onaylandı: {approve(args.id)}")
            return 0
        if args.command == "reject":
            print(f"Reddedildi: {reject(args.id, args.reason)}")
            return 0
    except (FileNotFoundError, ValueError) as exc:
        print(f"Hata: {exc}")
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
