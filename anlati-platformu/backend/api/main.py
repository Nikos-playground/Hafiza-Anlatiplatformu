"""Hafıza servis API'si (FastAPI) — 8001 portu.

Mevcut 8000 portundaki stdlib API'si değiştirilmez. CORS yalnızca yerel
frontend adresleriyle sınırlıdır. Hem geri bildirim hem öneri/şikayet
uç noktaları yalnızca onay kuyruğuna yazar; doğrudan yayın yapmaz.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import complaints, metrics_report, popularity, storage, suggestions
try:
    from tts.chatterbox_tts import is_available, prepare_package, status, synthesize
except Exception:  # pragma: no cover - tts opsiyonel
    def is_available() -> bool:
        return False

    def status() -> dict:
        return {
            "available": False,
            "model": None,
            "fallback": "web-speech-api",
            "download_required": True,
            "preparing": False,
        }

    def prepare_package() -> dict:
        return status()

    def synthesize(text, output_path) -> bool:
        return False

from .schemas import (
    ComplaintIn,
    ComplaintOut,
    FeedbackIn,
    FeedbackOut,
    PopularityIn,
    PopularityOut,
    SuggestionIn,
    SuggestionOut,
    TTSIn,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

app = FastAPI(
    title="Hafıza Servis API",
    description="Anonim geri bildirim, metrik özeti, öneri ve telif şikayeti uç noktaları.",
    version="0.1.0",
    docs_url="/api/docs",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    # Wi-Fi IP'si değiştiğinde CORS kırılmasın: özel LAN aralıklarına izin ver.
    allow_origin_regex=r"http://(?:localhost|127\.0\.0\.1|(?:10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+)):3000",
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "servis": "hafiza-api"}


@app.post("/api/feedback", response_model=FeedbackOut, status_code=201)
def create_feedback(payload: FeedbackIn) -> FeedbackOut:
    saved = storage.append_feedback(payload.model_dump(), root=PROJECT_ROOT)
    report = metrics_report.write_reports(root=PROJECT_ROOT)
    return FeedbackOut(id=saved["id"], status="kaydedildi", report=report["markdown"])


@app.get("/api/metrics")
def read_metrics() -> dict:
    return metrics_report.build_metrics(root=PROJECT_ROOT)


@app.post("/api/metrics/report")
def regenerate_report() -> dict:
    return metrics_report.write_reports(root=PROJECT_ROOT)


@app.post("/api/suggestions", response_model=SuggestionOut, status_code=201)
def create_suggestion(payload: SuggestionIn) -> SuggestionOut:
    saved = suggestions.append_suggestion(payload.model_dump(), root=PROJECT_ROOT)
    return SuggestionOut(id=saved["id"], status=saved["status"], queue_path=saved["queue_path"])


@app.post("/api/complaints", response_model=ComplaintOut, status_code=201)
def create_complaint(payload: ComplaintIn) -> ComplaintOut:
    saved = complaints.append_complaint(payload.model_dump(), root=PROJECT_ROOT)
    return ComplaintOut(id=saved["id"], status=saved["status"], queue_path=saved["queue_path"])


@app.post("/api/popularity", response_model=PopularityOut, status_code=201)
def record_popularity(payload: PopularityIn) -> PopularityOut:
    """Anonim olay; şema dışı alan ve kimliklendirici veri kabul edilmez."""
    saved = popularity.append_event(payload.model_dump(), root=PROJECT_ROOT)
    return PopularityOut(status=saved["status"], recorded=saved["recorded"])


@app.get("/api/popularity")
def read_popularity() -> dict:
    return popularity.summarize(root=PROJECT_ROOT)


@app.get("/api/tts/status")
def tts_status() -> dict:
    """Paket durumu; modeli yüklemediği için ilk çağrıda hızlıdır."""
    return status()


@app.post("/api/tts/prepare")
def tts_prepare() -> dict:
    """Sesli dinleme paketini tek seferde indirir/doğrular.

    Paket yerel önbellekteyse ağ çağrısı yapılmaz; eşzamanlı istekler
    sunucu tarafında serileştirilir.
    """
    return prepare_package()


@app.post("/api/tts")
def tts_synthesize(payload: TTSIn):
    if not is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "mesaj": (
                    "Chatterbox sesli dinleme paketi yerel önbellekte yok. "
                    "Paketi indirmek için /api/tts/prepare çağrılmalı; "
                    "o zamana kadar tarayıcı ses sentezi kullanılabilir."
                ),
                "fallback": "web-speech-api",
                "kurulum": "docs/tts/README.md",
            },
        )
    import uuid

    out_dir = PROJECT_ROOT / "backend" / "api" / "data" / "tts"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{uuid.uuid4().hex}.wav"
    ok = synthesize(payload.text, out_path)
    if not ok or not out_path.is_file():
        raise HTTPException(status_code=500, detail="Ses üretilemedi.")
    return FileResponse(out_path, media_type="audio/wav", filename="ses.wav")
