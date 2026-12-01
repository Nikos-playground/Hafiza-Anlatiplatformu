"""Referans grafiği için GraphQL/JSON uç noktası (iskelet).

Güvenlik kuralları:
- Yalnızca backend/data-model/approved/ altındaki ONAYLANMIŞ kayıtlar okunur.
- Bekleyen onay kuyruğu bu uç noktadan ASLA sunulmaz.
- Anonim kayıtlar anonymizer ile maskelenerek döndürülür.
- Sunucu içe aktarmada kendiliğinden başlamaz; run_server() açıkça çağrılmalıdır.

Uç noktalar:
    GET  /graph.json                -> nodlar ve kenarlar (time_span dahil)
    GET  /events/:id                -> tek onaylı olay
    GET  /events/:id/references     -> onaylı referans listeleri
    POST /graphql                   -> { "query": "{ graph { nodes { id } } }" }
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from .anonymizer import anonymize_record
from .reference_builder import RELATED_CONCEPTS_LABEL, SIMILAR_EVENTS_LABEL

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APPROVED_DIR = PROJECT_ROOT / "backend" / "data-model" / "approved"


def load_approved_records(directory: Path | None = None) -> list[dict[str, Any]]:
    """Onaylanmış kayıtları okur; dosya yoksa boş liste döner."""
    target = directory or APPROVED_DIR
    if not target.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(target.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(data, dict):
            records.append(anonymize_record(data))
    return records


def build_graph(records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Güvenli nod/kenar grafiği üretir.

    Onaylı referans dosyaları (record_id taşıyan kayıtlar) düğüm değildir;
    yalnızca düğümler arasında kenar üretir. Böylece kuyruktan gelen
    referans yükleri grafikte boş kimlikli düğüm olarak görünmez.
    """
    source = records if records is not None else load_approved_records()
    safe_records = [anonymize_record(record) for record in source]
    event_records = [record for record in safe_records if "record_id" not in record]
    reference_records = [record for record in safe_records if "record_id" in record]

    nodes = [
        {
            "id": record.get("id", ""),
            "type": record.get("type", ""),
            "title": record.get("title", ""),
            "time_span": record.get("time_span", {"begin": "", "end": ""}),
            "discipline": record.get("discipline", ""),
        }
        for record in event_records
    ]

    known_ids = {node["id"] for node in nodes}
    edges: list[dict[str, Any]] = []

    for payload in reference_records:
        source_id = str(payload.get("record_id", ""))
        if source_id not in known_ids:
            continue
        for label in (SIMILAR_EVENTS_LABEL, RELATED_CONCEPTS_LABEL):
            for ref in payload.get(label, []) or []:
                target_id = ref.get("id") if isinstance(ref, dict) else None
                if target_id and target_id in known_ids:
                    edges.append({"from": source_id, "to": target_id, "kind": label})

    # Geriye dönük uyumluluk: referansları kaydın içinde tutan eski kayıtlar.
    for record in event_records:
        source_id = record.get("id", "")
        for label in (SIMILAR_EVENTS_LABEL, RELATED_CONCEPTS_LABEL):
            for ref in record.get(label, []) or []:
                target_id = ref.get("id") if isinstance(ref, dict) else None
                if target_id and target_id in known_ids:
                    edge = {"from": source_id, "to": target_id, "kind": label}
                    if edge not in edges:
                        edges.append(edge)

    # İki kayıt birbirini referans gösterdiğinde aynı yay çift yönlü üretilir.
    # Graf görselinde ve "bağlantı sayısı" istatistiklerinde tek kenar sayılır.
    unique_edges: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, str, str]] = set()
    for edge in edges:
        left, right = sorted((edge["from"], edge["to"]))
        key = (left, right, edge["kind"])
        if key not in seen_pairs:
            seen_pairs.add(key)
            unique_edges.append(edge)
    return {"nodes": nodes, "edges": unique_edges}


def get_event(
    event_id: str, records: list[dict[str, Any]] | None = None
) -> dict[str, Any] | None:
    """Tek onaylı olayı döndürür; yoksa None."""
    source = records if records is not None else load_approved_records()
    for record in source:
        if str(record.get("id")) == str(event_id) and "record_id" not in record:
            return anonymize_record(record)
    return None


def get_event_references(
    event_id: str, records: list[dict[str, Any]] | None = None
) -> dict[str, Any]:
    """Onaylı referans önerilerini iki listede döndürür (bekleyenler dahil değil)."""
    source = records if records is not None else load_approved_records()
    payload: dict[str, Any] = {
        SIMILAR_EVENTS_LABEL: [],
        RELATED_CONCEPTS_LABEL: [],
    }
    for record in source:
        if str(record.get("record_id")) != str(event_id):
            continue
        for label in (SIMILAR_EVENTS_LABEL, RELATED_CONCEPTS_LABEL):
            entries = record.get(label) or []
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                safe_entry = {
                    key: value
                    for key, value in entry.items()
                    if key not in {"title", "core_sentence", "detail_sentences"}
                }
                title = entry.get("title")
                safe_entry["title"] = (
                    "[anonim]" if entry.get("anonymized") is True else title
                )
                payload[label].append(safe_entry)
    return payload


def execute_graphql(query: str, records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Desteklenen sabit sorgu şekli için graf verisini döndürür."""
    normalized = " ".join(query.split()).lower()
    graph = build_graph(records)
    if "nodes" in normalized and "edges" not in normalized:
        return {"data": {"graph": {"nodes": graph["nodes"]}}}
    if "edges" in normalized and "nodes" not in normalized:
        return {"data": {"graph": {"edges": graph["edges"]}}}
    return {"data": {"graph": graph}}


class GraphHandler(BaseHTTPRequestHandler):
    """Minimal JSON/GraphQL istek işleyicisi."""

    def _send(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = unquote(self.path.split("?")[0])

        if path == "/graph.json":
            self._send(build_graph())
            return

        if path.startswith("/events/"):
            rest = path[len("/events/") :].strip("/")
            if rest.endswith("/references"):
                event_id = rest[: -len("/references")].rstrip("/")
                self._send(get_event_references(event_id))
                return
            event = get_event(rest)
            if event is None:
                self._send({"error": "olay bulunamadi"}, status=404)
            else:
                self._send(event)
            return

        self._send({"error": "bulunamadi"}, status=404)

    def do_POST(self) -> None:  # noqa: N802
        if self.path.split("?")[0] != "/graphql":
            self._send({"error": "bulunamadi"}, status=404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            query = str(payload.get("query", ""))
        except (json.JSONDecodeError, ValueError):
            self._send({"error": "gecersiz istek"}, status=400)
            return
        self._send(execute_graphql(query))


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Sunucuyu başlatır (yalnızca açıkça çağrıldığında)."""
    ThreadingHTTPServer((host, port), GraphHandler).serve_forever()
