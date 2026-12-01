"""Adil kullanım / belirsiz lisans kuyruğu yöneticisi.

Kuyruk dizini: approval-queue/wikipedia-fair-use/
Her kayıt şunları içerir: dosya adı, kaynak madde, adil kullanım gerekçesi, lisans.

CLI:
    list
    approve <id>
    reject <id> --reason "..."

- Onaylanan kayıtlar backend/data-model/approved/ altına taşınır.
- Reddedilenler docs/rejections/ altına gerekçesiyle yazılır.
- Onay/ret işlemleri kullanıcı kararıdır; bu modül otomatik karar vermez.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUEUE_DIR = PROJECT_ROOT / "approval-queue" / "wikipedia-fair-use"
APPROVED_DIR = PROJECT_ROOT / "backend" / "data-model" / "approved"
REJECTIONS_DIR = PROJECT_ROOT / "docs" / "rejections"

REQUIRED_FIELDS = ("file_name", "source_article", "fair_use_reason", "license")


def _read_record(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def list_records() -> list[dict[str, Any]]:
    """Kuyruktaki kayıtları dosya adıyla birlikte döndürür."""
    if not QUEUE_DIR.exists():
        return []
    records = []
    for path in sorted(QUEUE_DIR.glob("*.json")):
        try:
            data = _read_record(path)
        except (json.JSONDecodeError, OSError):
            continue
        records.append(
            {
                "id": path.stem,
                "file_name": data.get("file_name", ""),
                "source_article": data.get("source_article", ""),
                "fair_use_reason": data.get("fair_use_reason", ""),
                "license": data.get("license", ""),
            }
        )
    return records


def print_records(records: list[dict[str, Any]]) -> None:
    """Kayıtları okunabilir tablo olarak yazdırır."""
    if not records:
        print("Kuyruk boş.")
        return
    for rec in records:
        print(
            f"[{rec['id']}] dosya={rec['file_name']} | "
            f"madde={rec['source_article']} | "
            f"gerekce={rec['fair_use_reason']} | "
            f"lisans={rec['license']}"
        )


def _find_path(record_id: str) -> Path:
    path = QUEUE_DIR / f"{record_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Kuyrukta böyle kayıt yok: {record_id}")
    return path


def approve(record_id: str) -> Path:
    """Kaydı onaylanmış şemalar dizinine taşır."""
    path = _find_path(record_id)
    data = _read_record(path)
    missing = [f for f in REQUIRED_FIELDS if not data.get(f)]
    if missing:
        raise ValueError(f"Eksik alanlar: {', '.join(missing)}")

    APPROVED_DIR.mkdir(parents=True, exist_ok=True)
    data["status"] = "approved"
    target = APPROVED_DIR / f"{record_id}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    path.unlink()
    return target


def reject(record_id: str, reason: str) -> Path:
    """Kaydı gerekçesiyle birlikte reddedilenler dizinine yazar."""
    if not reason.strip():
        raise ValueError("Ret için --reason zorunludur")
    path = _find_path(record_id)
    data = _read_record(path)
    data["status"] = "rejected"
    data["rejection_reason"] = reason.strip()

    REJECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    target = REJECTIONS_DIR / f"{record_id}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    path.unlink()
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Wikipedia adil kullanım kuyruğu")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="Kuyruktaki kayıtları listeler")

    ap = sub.add_parser("approve", help="Kaydı onaylar ve approved/ altına taşır")
    ap.add_argument("id", help="Kayıt kimliği (dosya adı, .json olmadan)")

    rj = sub.add_parser("reject", help="Kaydı gerekçeyle reddeder")
    rj.add_argument("id", help="Kayıt kimliği")
    rj.add_argument("--reason", required=True, help="Ret gerekçesi")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "list":
        print_records(list_records())
        return 0
    if args.command == "approve":
        target = approve(args.id)
        print(f"Onaylandi: {target}")
        return 0
    if args.command == "reject":
        target = reject(args.id, args.reason)
        print(f"Reddedildi: {target}")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
