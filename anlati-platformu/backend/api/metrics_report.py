"""Geri bildirim metriklerinin toplanması ve ``docs/metrics/`` raporları.

Raporlar yerel depodan üretilir; PostgreSQL adaptörü opsiyoneldir ve aynı
veriyi yansıtır. Açık uçlu yorumlar ham olarak rapora yazılmaz: yalnızca
anahtar sözcük temelli tema sayımları tutulur.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import storage

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_RELATIVE = Path("docs") / "metrics"
PRIVACY_NOTE = "IP ve kimlik bilgisi saklanmaz; yorumlar ham rapora yazılmaz."

SCALES = ("clarity", "progressive_access")
THEME_KEYWORDS: dict[str, tuple[str, ...]] = {
    "anlaşılabilirlik": ("anlaşıl", "net", "açık", "cümle", "sade"),
    "kademeli erişim": ("kademeli", "detay", "öz", "açıklama", "katman"),
    "hız ve performans": ("hız", "yavaş", "gecik", "performans"),
    "mobil deneyim": ("mobil", "telefon", "kaydırma", "reels", "dikey"),
    "erişilebilirlik": ("erişil", "klavye", "ekran okuyucu", "renk", "kontrast"),
    "içerik ve atıf": ("kaynak", "atıf", "telif", "bağlantı", "referans"),
}


def _average(records: list[dict[str, Any]], key: str) -> float | None:
    values = [int(item[key]) for item in records if key in item]
    return round(sum(values) / len(values), 2) if values else None


def _distribution(records: list[dict[str, Any]], key: str) -> dict[str, int]:
    counter = Counter(int(item[key]) for item in records if key in item)
    return {str(value): counter.get(value, 0) for value in range(1, 6)}


def _themes(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counter: Counter[str] = Counter()
    for record in records:
        text = str(record.get("comment", "")).casefold()
        for theme, words in THEME_KEYWORDS.items():
            if any(word in text for word in words):
                counter[theme] += 1
    return [
        {"theme": theme, "count": count}
        for theme, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    ]


def summarise(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Verilen kayıt kümesi için toplulaştırılmış metrikler."""
    return {
        "total": len(records),
        "averages": {key: _average(records, key) for key in SCALES},
        "distribution": {key: _distribution(records, key) for key in SCALES},
        "comment_count": sum(1 for record in records if str(record.get("comment", "")).strip()),
        "themes": _themes(records),
        "last_feedback_at": records[-1].get("created_at") if records else None,
        "storage": "yerel JSONL (+ isteğe bağlı PostgreSQL)",
    }


def build_metrics(*, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    summary = summarise(storage.list_feedback(root=root))
    return {
        "generated_at": storage.now_iso(),
        "privacy": PRIVACY_NOTE,
        **summary,
    }


def _render_markdown(month: str, summary: dict[str, Any]) -> str:
    def table(key: str) -> list[str]:
        rows = ["| Puan | Kayıt |", "|---|---:|"]
        rows.extend(f"| {score} | {count} |" for score, count in summary["distribution"][key].items())
        return rows

    labels = {"clarity": "Anlaşılırlık", "progressive_access": "Kademeli erişim"}
    lines = [
        f"# Geri bildirim raporu — {month}",
        "",
        f"- Oluşturulma: {storage.now_iso()}",
        f"- Toplam geri bildirim: **{summary['total']}**",
        f"- Yorum içeren geri bildirim: {summary['comment_count']}",
        f"- Depolama: {summary['storage']}",
        "",
        "| Ölçek | Ortalama |",
        "|---|---:|",
    ]
    for key in SCALES:
        value = summary["averages"][key]
        lines.append(f"| {labels[key]} | {value if value is not None else '—'} |")
    lines.append("")
    for key in SCALES:
        lines.extend([f"## {labels[key]} dağılımı", "", *table(key), ""])
    lines.extend(["## Yorum temaları", ""])
    if summary["themes"]:
        lines.extend(["| Tema | Kayıt |", "|---|---:|"])
        lines.extend(f"| {item['theme']} | {item['count']} |" for item in summary["themes"])
    else:
        lines.append("Henüz tema eşleşmesi yok.")
    lines.extend(
        [
            "",
            "## Gizlilik",
            "",
            PRIVACY_NOTE,
            "Açık uçlu yorumların metni bu raporda yer almaz; yalnızca tema sayımları tutulur.",
            "",
        ]
    )
    return "\n".join(lines)


def write_reports(*, root: Path = PROJECT_ROOT) -> dict[str, Any]:
    """Aylık Markdown raporu ve ``latest.json`` özetini (yeniden) yazar."""
    base = Path(root) / REPORT_RELATIVE
    base.mkdir(parents=True, exist_ok=True)
    metrics = build_metrics(root=root)
    records = storage.list_feedback(root=root)

    latest = base / "latest.json"
    latest.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    months = sorted({str(item.get("created_at", ""))[:7] for item in records if item.get("created_at")})
    if not months:
        months = [datetime.now(timezone.utc).strftime("%Y-%m")]
    written: list[str] = []
    for month in months:
        subset = [item for item in records if str(item.get("created_at", "")).startswith(month)]
        path = base / f"{month}.md"
        path.write_text(_render_markdown(month, summarise(subset)), encoding="utf-8")
        written.append(path.relative_to(base).as_posix())
    return {
        "json": latest.relative_to(base).as_posix(),
        "markdown": written[-1],
        "months": written,
    }
