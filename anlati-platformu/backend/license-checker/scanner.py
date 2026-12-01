"""Lisans tarayıcısı: ScanCode Toolkit ve Licensecheck çağrıları.

Bu modül harici araçları KURMAZ ve kendiliğinden ÇALIŞTIRMAZ. Araçlar missing
ise yapılandırılmış hata döndürür. Tarama sonucuna göre:
- rules.yaml auto_approve listesi -> otomatik işlenebilir,
- queue_for_approval listesi     -> onay kuyruğuna yönlendirilir.

Hiçbir sonuç burada yayına alınmaz; yayın ayrı kullanıcı onayıdır.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RULES_PATH = Path(__file__).resolve().parent / "rules.yaml"
QUEUE_DIR = PROJECT_ROOT / "approval-queue"


class ToolUnavailable(RuntimeError):
    """İstenen tarama aracı sistemde bulunamadı."""


def _parse_scalar(raw: str) -> Any:
    text = raw.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        return [_parse_scalar(part) for part in inner.split(",")] if inner else []
    lowered = text.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if text.isdigit():
        return int(text)
    return text


def _minimal_yaml(text: str) -> dict[str, Any]:
    """rules.yaml için küçük bir YAML okuyucu (PyYAML yoksa kullanılır)."""
    lines = [
        (len(raw) - len(raw.lstrip(" ")), raw.strip())
        for raw in text.splitlines()
    ]
    lines = [(indent, content) for indent, content in lines if content and not content.startswith("#")]
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]
    index = 0

    while index < len(lines):
        indent, content = lines[index]
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if content.startswith("- "):
            if isinstance(parent, list):
                parent.append(_parse_scalar(content[2:]))
            index += 1
            continue

        if ":" in content:
            key, _, rest = content.partition(":")
            key, rest = key.strip(), rest.strip()
            if rest:
                parent[key] = _parse_scalar(rest)
                index += 1
                continue
            next_indent, next_content = lines[index + 1] if index + 1 < len(lines) else (-1, "")
            if next_content.startswith("- ") and next_indent > indent:
                parent[key] = []
            else:
                parent[key] = {}
            stack.append((indent, parent[key]))
            index += 1
            continue

        index += 1
    return root


def load_rules(path: Path | None = None) -> dict[str, Any]:
    """rules.yaml dosyasını okur; PyYAML varsa onu, yoksa yerel okuyucuyu kullanır."""
    target = path or RULES_PATH
    text = target.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text) or {}
    except ImportError:
        return _minimal_yaml(text)


def normalize_license(raw: Any) -> str:
    """Tarama araçlarının lisans etiketini proje enum'una yaklaştırır."""
    if raw is None:
        return "belirsiz"
    text = str(raw).strip().lower().replace("_", "-")
    aliases = {
        "public domain": "public-domain",
        "pd": "public-domain",
        "cc0": "CC0",
        "cc-zero": "CC0",
        "cc-by": "CC-BY",
        "cc by": "CC-BY",
        "cc-by-sa": "CC-BY-SA",
        "cc by-sa": "CC-BY-SA",
        "fair use": "fair-use",
    }
    if text in aliases:
        return aliases[text]
    if "by-sa" in text:
        return "CC-BY-SA-4.0" if "4.0" in text else "CC-BY-SA-3.0"
    if "cc-by" in text or "cc by" in text:
        return "CC-BY"
    if "cc0" in text or "cc-zero" in text:
        return "CC0"
    if "public domain" in text:
        return "public-domain"
    if "fair use" in text or "non-free" in text:
        return "fair-use"
    return "belirsiz"


def decide(license_value: str, rules: dict[str, Any] | None = None) -> str:
    """'auto' veya 'queue' kararını rules.yaml'a göre döndürür (karar değil, sınıflama)."""
    rules = rules or load_rules()
    approved = rules.get("auto_approve", [])
    queued = rules.get("queue_for_approval", [])
    if license_value in approved:
        return "auto"
    if license_value in queued:
        return "queue"
    return "queue"


def require_tool(name: str) -> str:
    """Araç yolunu döndürür veya ToolUnavailable fırlatır."""
    location = shutil.which(name)
    if not location:
        raise ToolUnavailable(
            f"{name} bulunamadı. Kurulum onayı alınmadan araç kurulmaz."
        )
    return location


def run_scancode(target: Path, timeout: int = 120) -> list[dict[str, Any]]:
    """ScanCode Toolkit CLI çağrısı (araç kuruluysa)."""
    binary = require_tool("scancode")
    result = subprocess.run(
        [binary, "--json-pp", "-", str(target)],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    payload = json.loads(result.stdout or "{}")
    files = payload.get("files", [])
    return [
        {
            "path": item.get("path", ""),
            "licenses": [
                entry.get("short_name", entry.get("key", ""))
                for entry in item.get("licenses", [])
            ],
        }
        for item in files
    ]


def run_licensecheck(target: Path, timeout: int = 60) -> str:
    """Licensecheck CLI çağrısı (araç kuruluysa)."""
    binary = require_tool("licensecheck")
    result = subprocess.run(
        [binary, str(target)],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return (result.stdout or "").strip()


def scan_file(target: Path, rules: dict[str, Any] | None = None) -> dict[str, Any]:
    """Tek dosyayı iki araçla tarar; bulunamayan araçları hata olarak bildirir."""
    rules = rules or load_rules()
    report: dict[str, Any] = {"path": str(target), "tools": {}, "decision": "queue"}
    raw_licenses: list[str] = []

    try:
        entries = run_scancode(target)
        report["tools"]["scancode"] = {"ok": True, "entries": entries}
        for entry in entries:
            raw_licenses.extend(entry.get("licenses", []))
    except (ToolUnavailable, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        report["tools"]["scancode"] = {"ok": False, "error": str(exc)}

    try:
        raw = run_licensecheck(target)
        report["tools"]["licensecheck"] = {"ok": True, "raw": raw}
        if raw:
            raw_licenses.append(raw.splitlines()[0])
    except (ToolUnavailable, subprocess.SubprocessError) as exc:
        report["tools"]["licensecheck"] = {"ok": False, "error": str(exc)}

    license_value = normalize_license(raw_licenses[0]) if raw_licenses else "belirsiz"
    report["license"] = license_value
    report["license_verified"] = license_value != "belirsiz"
    report["decision"] = decide(license_value, rules)
    return report


def queue_target(record_id: str) -> Path:
    """Belirsiz lisanslı kaydın yazılacağı kuyruk dosya yolu."""
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    return QUEUE_DIR / f"{record_id}.json"


def persist_to_queue(record: dict[str, Any], record_id: str) -> Path:
    """Kaydı onay kuyruğuna yazar (yayın değildir)."""
    path = queue_target(record_id)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
