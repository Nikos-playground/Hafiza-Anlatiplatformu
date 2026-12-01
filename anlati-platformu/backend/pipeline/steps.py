"""Pipeline adımları: collect → license_check → cidoc_map →
narrative_generate → reference_build → editor_queue.

Her fonksiyon saf-ish çalışır: yerel dosyaları okur, bir çıktı sözlüğü döndürür.
Kuyruğa yazma ve onay kontrolü ``event_pipeline.Pipeline`` sınıfındadır.
Hiçbir adım dış kaynak indirmez, LLM/API çağırmaz veya yayınlamaz.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

STEPS: tuple[str, ...] = (
    "collect",
    "license_check",
    "cidoc_map",
    "narrative_generate",
    "reference_build",
    "editor_queue",
)

MANDATORY_FIELDS: tuple[str, ...] = (
    "source_url",
    "license",
    "license_verified",
    "anonymized",
    "collected_at",
    "language",
)


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def collect(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Yerel onaylı kaydı alır; eksik zorunlu alanları raporlar."""
    missing = [field for field in MANDATORY_FIELDS if field not in record]
    return {
        "adim": "collect",
        "kayit_id": record.get("id"),
        "kaynak": f"backend/data-model/approved/{record.get('id', 'bilinmeyen')}.json",
        "source_url": record.get("source_url"),
        "license": record.get("license"),
        "language": record.get("language"),
        "eksik_zorunlu_alanlar": missing,
        "kayit": record,
        "not": "Yalnızca yerel onaylı kayıt okundu; dış veri çekimi yapılmadı.",
    }


def license_check(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """rules.yaml kurallarına göre otomatik işleme / onay kuyruğu kararı."""
    rules_path = Path(context["root"]) / "backend" / "license-checker" / "rules.yaml"
    rules = yaml.safe_load(rules_path.read_text(encoding="utf-8")) or {}
    auto = set(rules.get("auto_approve", []))
    queue = set(rules.get("queue_for_approval", []))
    reasons: list[str] = []

    license_value = record.get("license")
    if license_value in auto:
        reasons.append(f"Lisans otomatik onay listesinde: {license_value}")
    elif license_value in queue:
        reasons.append(f"Lisans onay kuyruğu listesinde: {license_value}")
    else:
        reasons.append(f"Lisans tanınmadı: {license_value}")

    if record.get("license_verified") is not True:
        reasons.append("license_verified true değil")
    if record.get("language") != "tr":
        reasons.append("language=tr değil; çeviri/onay kapısı")
    if "wikipedia" in record and not record.get("attribution_text"):
        reasons.append("Vikipedi kaynaklı kayıtta attribution_text eksik")

    decision = (
        "otomatik-islenebilir"
        if license_value in auto
        and record.get("license_verified") is True
        and record.get("language") == "tr"
        and not any("eksik" in item or "değil" in item for item in reasons)
        else "onay-kuyrugu"
    )
    return {
        "adim": "license_check",
        "kayit_id": record.get("id"),
        "karar": decision,
        "gerekceler": reasons,
        "kurallar": rules_path.relative_to(context["root"]).as_posix(),
        "fsek_notu": rules.get("fsek", {}).get("reference", ""),
        "not": "Karar yönlendirmedir; yayın onayı değildir.",
    }


def cidoc_map(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """CIDOC eşleme tablosundaki alanları yerel kayıtla doldurur."""
    mapping_path = Path(context["root"]) / "backend" / "data-model" / "cidoc-mapping.json"
    mapping = _read_json(mapping_path)
    classes: dict[str, Any] = {}
    for name, spec in mapping.get("classes", {}).items():
        fields = {
            field: record.get(field)
            for field in spec.get("mapped_fields", [])
            if field in record
        }
        classes[name] = {
            "cidoc": spec.get("cidoc"),
            "label": spec.get("label"),
            "alanlar": fields,
        }
    return {
        "adim": "cidoc_map",
        "kayit_id": record.get("id"),
        "esleme_dosyasi": mapping_path.relative_to(context["root"]).as_posix(),
        "esleme_durumu": mapping.get("status"),
        "siniflar": classes,
        "not": "Eşleme tablosu taslaktır; şema değişikliği yapılmaz.",
    }


def load_template(templates_dir: Path, discipline: str) -> tuple[dict[str, Any], Path]:
    """Disiplin şablonunu YAML'dan okur; bilinmeyen disiplinde genel şablon."""
    safe = "".join(char for char in str(discipline or "") if char.isalnum() or char in "-_")
    target = templates_dir / f"{safe}.yaml" if safe else None
    if not target or not target.exists():
        target = templates_dir / "genel.yaml"
    with target.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}, target


def narrative_generate(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Şablon tabanlı anlatı üretir; dış model/API kullanılmaz."""
    template, path = load_template(Path(context["templates_dir"]), record.get("discipline", ""))
    details = [str(item) for item in record.get("detail_sentences", []) or []]
    narrative = {
        "baslik": str(template.get("lead", "")).format(
            title=record.get("title", ""), discipline=record.get("discipline", "")
        ),
        "oz": str(template.get("core_pattern", "{core_sentence}")).format(
            title=record.get("title", ""),
            core_sentence=record.get("core_sentence", ""),
            discipline=record.get("discipline", ""),
        ),
        "detay_basligi": template.get("detail_intro", "Bağlam"),
        "detaylar": [
            str(template.get("detail_pattern", "{sentence}")).format(sentence=item)
            for item in details
        ],
        "kapanis": template.get("closing", ""),
    }
    return {
        "adim": "narrative_generate",
        "kayit_id": record.get("id"),
        "disiplin": record.get("discipline"),
        "sablon": path.name,
        "anlati": narrative,
        "ton": template.get("tone", ""),
        "atif_zorunlu": bool(template.get("citation_required", True)),
        "yasaklar": list(template.get("forbidden", []) or []),
        "not": "Şablon tabanlı üretim; LLM/API çağrısı yok, kaynak dışı iddia eklenmez.",
    }


def reference_build(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Mevcut referans üreticiyi kullanır; çıktı onay kuyruğunda kalır."""
    from timeline.reference_builder import build_references  # yerel modül

    approved_dir = Path(context["root"]) / "backend" / "data-model" / "approved"
    candidates = [
        _read_json(path)
        for path in sorted(approved_dir.glob("*.json"))
        if not path.name.startswith("refs-") and path.name != "README.md"
    ]
    payload = build_references(record, candidates)
    return {
        "adim": "reference_build",
        "kayit_id": record.get("id"),
        "aday_sayisi": len(candidates),
        "referanslar": payload,
        "not": "Referanslar otomatik öneridir; yayın için ayrı onay gerekir.",
    }


def editor_queue(record: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Son adım: çıktıları editör incelemesine bırakır, yayınlamaz."""
    return {
        "adim": "editor_queue",
        "kayit_id": record.get("id"),
        "status": "pending",
        "devralan": "editör",
        "beklenen_onay": "editör + denetçi",
        "not": "Yayın/prod dağıtım onayı verilmedi; değişiklik onaylı klasöre kopyalanmaz.",
    }


STEP_FUNCTIONS = {
    "collect": collect,
    "license_check": license_check,
    "cidoc_map": cidoc_map,
    "narrative_generate": narrative_generate,
    "reference_build": reference_build,
    "editor_queue": editor_queue,
}
