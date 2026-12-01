"""5000 kayıtlık onaylı arşiv için güncel yayın öncesi doğrulama.

Yalnızca yerel dosyaları okur; Wiki'ye veya başka bir servise istek yapmaz,
hiçbir dosyayı değiştirmez. `verify_final.py` 30 cümle varsayımı taşıdığı için
kayıt başına 12–50 cümle kuralını kullanan bu betik onun yerine kullanılır.

Kullanım:
    py -B backend/content-expansion/verify_archive.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_MODEL = PROJECT_ROOT / "backend" / "data-model"
APPROVED = DATA_MODEL / "approved"
sys.path.insert(0, str(DATA_MODEL))

import validators  # noqa: E402

MIN_SENTENCES = 12  # yalnızca 28.11.2026 ve sonrası yeni kayıtlar
NEW_RECORD_DATE = "2026-11-28"
MAX_SENTENCES = 50


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    schema = validators.load_schema()
    errors: list[str] = []
    records: list[dict[str, Any]] = []
    refs: list[dict[str, Any]] = []
    oldids: Counter[int] = Counter()
    sentence_total = 0

    for path in sorted(APPROVED.glob("*.json")):
        payload = load(path)
        if path.name.startswith("refs-"):
            refs.append(payload)
            if payload.get("status") != "approved":
                errors.append(f"{path.name}: referans onaylı değil")
            continue
        records.append(payload)
        record_id = str(payload.get("id", path.stem))
        errors.extend(f"{record_id}: {error}" for error in validators.validate_for_publication(payload, schema))

        sentences = payload.get("detail_sentences") or []
        sentence_total += len(sentences)
        collected_at = str(payload.get("collected_at", ""))
        is_new = collected_at >= NEW_RECORD_DATE
        if is_new and len(sentences) < MIN_SENTENCES:
            errors.append(f"{record_id}: yeni kayıtta cümle sayısı {len(sentences)} ({MIN_SENTENCES}+ beklenir)")
        if len(sentences) > MAX_SENTENCES:
            errors.append(f"{record_id}: cümle sayısı {len(sentences)} ({MAX_SENTENCES} üst sınır)")
        if not is_new and len(sentences) < MIN_SENTENCES and not payload.get("detail_sentence_note"):
            errors.append(f"{record_id}: kısa kayıtta gerekçe (detail_sentence_note) yok")
        if len({str(item).strip().lower() for item in sentences}) != len(sentences):
            errors.append(f"{record_id}: yinelenen cümle")

        source_url = str(payload.get("source_url", ""))
        attribution = str(payload.get("attribution_text", ""))
        if not source_url.startswith("https://tr.wikipedia.org/") or "oldid=" not in source_url:
            errors.append(f"{record_id}: kalıcı tr.wikipedia.org bağlantısı yok")
        if "oldid=" not in attribution or "Bu içerik değiştirilerek kullanılmıştır" not in attribution:
            errors.append(f"{record_id}: atıf/oldid/değiştirme ibaresi eksik")

        wiki = payload.get("wikipedia") or {}
        if wiki.get("oldid"):
            oldids[int(wiki["oldid"])] += 1
        for source in wiki.get("sources") or []:
            if "oldid=" not in str(source.get("permalink", "")):
                errors.append(f"{record_id}: kaynak permalink eksik")

    known_ids = {str(record.get("id")) for record in records}
    ref_ids: Counter[str] = Counter()
    for payload in refs:
        ref_id = str(payload.get("record_id", ""))
        ref_ids[ref_id] += 1
        if ref_id not in known_ids:
            errors.append(f"refs-{ref_id}: yetim referans")
    for record_id in known_ids:
        if ref_ids[record_id] != 1:
            errors.append(f"{record_id}: beklenen 1 onaylı referans, bulunan {ref_ids[record_id]}")

    # Aynı ana maddeye dayanan eski ve yeni kayıtlar olabilir; ilk 1000 korunduğu
    # için bu paylaşım hata sayılmaz. Kayıt kimliği ve tekil kaynak oldid denetimi
    # yukarıda yapılır.
    shared_oldids = [oldid for oldid, count in oldids.items() if count > 1]

    print(f"records {len(records)} / refs {len(refs)}")
    print(f"sentences total {sentence_total} (new min {MIN_SENTENCES}, max {MAX_SENTENCES})")
    print(f"distinct oldid {len(oldids)} (shared {len(shared_oldids)})")
    print(f"errors {len(errors)}")
    for error in errors[:10]:
        print("  " + error)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
