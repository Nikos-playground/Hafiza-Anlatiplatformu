"""Hafıza olay kayıtları için yerel şema doğrulama fonksiyonları.

Bu modül yalnızca onaylı görev kapsamında üretilmiştir. Harici kaynaktan veri
çekmez, telif kararı vermez; yalnızca yerel şemayı ve kayıt alanlarını kontrol
eder. Yayın onayı bu fonksiyonların dışında, kullanıcı tarafından verilir.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError as exc:  # pragma: no cover - bağımlılık ortamda yoksa
    raise ImportError(
        "Bu modül jsonschema gerektirir. Kurulum: pip install jsonschema"
    ) from exc


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_PATH = BASE_DIR / "schema.json"

# SKILL.md Telif Kuralları ile aynı küme.
AUTO_LICENSES = frozenset(
    {"public-domain", "CC0", "CC-BY", "CC-BY-SA-3.0", "CC-BY-SA-4.0"}
)
APPROVAL_REQUIRED_LICENSES = frozenset({"fair-use", "belirsiz"})


def load_schema(path: Path | None = None) -> dict[str, Any]:
    """schema.json dosyasını okur ve sözlük olarak döndürür."""
    target = path or SCHEMA_PATH
    with target.open(encoding="utf-8") as handle:
        return json.load(handle)


def _format_error(error: Any) -> str:
    location = ".".join(str(part) for part in error.absolute_path) or "<kök>"
    return f"{location}: {error.message}"


def validate_event(
    record: dict[str, Any], schema: dict[str, Any] | None = None
) -> list[str]:
    """Kaydı şemaya göre doğrular; bulunan hataların listesini döndürür.

    Hata yoksa boş liste döner. Bu fonksiyon telif veya yayın kararı vermez.
    """
    validator = Draft202012Validator(
        schema or load_schema(), format_checker=FormatChecker()
    )
    errors = sorted(
        validator.iter_errors(record),
        key=lambda item: tuple(str(part) for part in item.absolute_path),
    )
    return [_format_error(error) for error in errors]


def is_valid_event(
    record: dict[str, Any], schema: dict[str, Any] | None = None
) -> bool:
    """Kayıt şemaya uyuyorsa True döndürür."""
    return not validate_event(record, schema)


def requires_approval(record: dict[str, Any]) -> bool:
    """SKILL.md kurallarına göre kaydın onay kuyruğuna düşüp düşmeyeceğini söyler.

    Belirsiz/adil kullanım lisansı, doğrulanmamış lisans veya yabancı dil
    durumlarında True döner. Bu bir karar değil, yönlendirme sinyalidir.
    """
    license_value = record.get("license")

    if license_value in APPROVAL_REQUIRED_LICENSES:
        return True
    if license_value not in AUTO_LICENSES:
        return True
    if record.get("license_verified") is not True:
        return True
    if record.get("language") == "other":
        return True
    return False


def validate_for_publication(
    record: dict[str, Any], schema: dict[str, Any] | None = None
) -> list[str]:
    """Şema hatalarını ve yayın öncesi onay gereksinimini birlikte döndürür."""
    errors = validate_event(record, schema)
    if requires_approval(record):
        errors.append(
            "onay-kuyrugu: kayıt yayına alınmadan önce kullanıcı onayı gerektirir"
        )
    return errors
