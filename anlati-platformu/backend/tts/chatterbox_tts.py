"""Chatterbox Multilingual TTS sarmalayıcısı (açık kaynak).

Chatterbox (Resemble AI) MIT lisanslı, çok dilli bir TTS modelidir.
Türkçe desteklenir (language_id='tr'). Model HuggingFace üzerinden indirilir
ve yerelde çalışır; hiçbir metin dışarı gönderilmez.

Paket indirme tek seferde tamamlanır:
- İndirme yalnızca acikça çağrılan ``prepare_package()`` ile yapılır.
- ``snapshot_download`` gerekli dosyaları tek çağrıda alır; hepsi doğrulanmadan
  paket hazır sayılmaz ve model yüklenmez.
- Doğrulama sonrası yerel bir işaret dosyası yazılır; sonraki çağrılar yalnızca
  yerel önbelleği kullanır (yeniden indirme / kısmi indirme yok).
- Ses üretimi sırasında asla indirme yapılmaz.

Telif/gizlilik notu:
- Chatterbox modeli MIT lisanslıdır.
- Ses klonlama (audio_prompt_path) özelliği telifli sesleri klonlamak için
  kullanılmamalıdır; bu modül varsayılan konuşmacıyı kullanır (klonlama yok).
- Üretilen ses, kaynak metnin (CC-BY-SA-4.0) ve modelin türevi sayılır;
  yeniden dağıtımda her iki lisansa uyulmalıdır.
- Model, Perth watermark içerir (Resemble AI provenance izi).
- Oynatma hızı yalnızca tarayıcıda değiştirilir; üretilen WAV ve watermark
  değiştirilmez.
"""

from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path
from typing import Optional

import numpy as np
import torch
import soundfile as sf

REPO_ID = "ResembleAI/chatterbox"
PACKAGE_FILES = (
    "ve.pt",
    "t3_mtl23ls_v2.safetensors",
    "s3gen.pt",
    "grapheme_mtl_merged_expanded_v1.json",
    "conds.pt",
    "Cangjie5_TC.json",
)
PACKAGE_MARKER = (
    Path(__file__).resolve().parents[2]
    / "backend"
    / "api"
    / "data"
    / "tts-package"
    / "package.json"
)

_MODEL = None
_MODEL_ERROR: Optional[str] = None
_PACKAGE_ERROR: Optional[str] = None
_PREPARING = False
_PACKAGE_LOCK = threading.Lock()


def _device() -> str:
    env = os.environ.get("HAFIZA_CHATTERBOX_DEVICE")
    if env:
        return env
    return "cuda" if torch.cuda.is_available() else "cpu"


def _files_present(snapshot: Optional[Path]) -> bool:
    if snapshot is None:
        return False
    try:
        return all(
            (snapshot / name).is_file() and (snapshot / name).stat().st_size > 0
            for name in PACKAGE_FILES
        )
    except OSError:
        return False


def _cache_root() -> Path:
    hub = os.environ.get("HF_HUB_CACHE")
    if hub:
        return Path(hub)
    home = os.environ.get("HF_HOME")
    if home:
        return Path(home) / "hub"
    return Path.home() / ".cache" / "huggingface" / "hub"


def _scan_local_snapshot() -> Optional[Path]:
    """HuggingFace çağrısı olmadan yerel snapshot dizinini bulur."""
    snapshots = _cache_root() / f"models--{REPO_ID.replace('/', '--')}" / "snapshots"
    if not snapshots.is_dir():
        return None
    try:
        candidates = sorted(
            (path for path in snapshots.iterdir() if path.is_dir()),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
    except OSError:
        return None
    for candidate in candidates:
        if _files_present(candidate):
            return candidate
    return None


def _local_snapshot() -> Optional[Path]:
    """Yalnızca yerel önbelleğe bakar; hiçbir koşulda indirme yapmaz."""
    try:
        from huggingface_hub import snapshot_download

        found = Path(
            snapshot_download(
                repo_id=REPO_ID,
                repo_type="model",
                allow_patterns=list(PACKAGE_FILES),
                local_files_only=True,
            )
        )
        if _files_present(found):
            return found
    except Exception:
        pass
    return _scan_local_snapshot()


def _marker_matches(snapshot: Path) -> bool:
    if not PACKAGE_MARKER.is_file():
        return False
    try:
        data = json.loads(PACKAGE_MARKER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    # Mutlak yerel yol yazılmaz; yalnızca snapshot dizin adı (repo hash'i)
    # doğrulanır. Böylece işaret dosyası makineden bağımsız kalır.
    if data.get("repo_id") != REPO_ID or data.get("snapshot") != snapshot.name:
        return False
    sizes = data.get("files") or {}
    return all(
        sizes.get(name) == (snapshot / name).stat().st_size for name in PACKAGE_FILES
    )


def _write_marker(snapshot: Path) -> None:
    payload = {
        "repo_id": REPO_ID,
        "snapshot": snapshot.name,
        "files": {name: (snapshot / name).stat().st_size for name in PACKAGE_FILES},
        "voice_cloning": False,
        "note": "Tek seferlik yerel paket doğrulaması; indirme tekrar edilmez.",
    }
    PACKAGE_MARKER.parent.mkdir(parents=True, exist_ok=True)
    tmp = PACKAGE_MARKER.with_name(PACKAGE_MARKER.name + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, PACKAGE_MARKER)


def package_status() -> dict:
    """Modeli yüklemeden paket durumunu döndürür (hızlı durum çağrısı)."""
    snapshot = _local_snapshot()
    cached = _files_present(snapshot)
    ready = False
    if cached and snapshot is not None:
        if not _marker_matches(snapshot):
            try:
                _write_marker(snapshot)
            except OSError:
                pass
        ready = _marker_matches(snapshot)
    return {
        "snapshot": str(snapshot) if snapshot is not None else None,
        "cached": cached,
        "package_ready": ready,
        "download_required": not cached,
        "preparing": _PREPARING,
        "package_error": _PACKAGE_ERROR,
    }


def prepare_package() -> dict:
    """Gerekli dosyaları tek seferde indirir ve doğrular.

    Paket zaten yerelde ise hiçbir ağ çağrısı yapılmaz. Eşzamanlı çağrılar
    kilit ile serileştirilir; indirme başarısızsa hata durumda tutulur ve
    model yüklenmez.
    """
    global _PREPARING, _PACKAGE_ERROR
    with _PACKAGE_LOCK:
        if _PREPARING:
            return status()
        current = package_status()
        if current["cached"]:
            return status()
        _PREPARING = True
        _PACKAGE_ERROR = None
        try:
            from huggingface_hub import snapshot_download

            found = Path(
                snapshot_download(
                    repo_id=REPO_ID,
                    repo_type="model",
                    allow_patterns=list(PACKAGE_FILES),
                    local_files_only=False,
                )
            )
            if not _files_present(found):
                raise RuntimeError("İndirme sonrası paket dosyaları eksik.")
            _write_marker(found)
        except Exception as exc:  # pragma: no cover - ortam bağımlı
            _PACKAGE_ERROR = f"{type(exc).__name__}: {exc}"
            try:
                PACKAGE_MARKER.unlink(missing_ok=True)
            except OSError:
                pass
        finally:
            _PREPARING = False
        return status()


def get_model():
    """Yerel paketten modeli yükler ve önbelleğe alır. İndirme yapmaz."""
    global _MODEL, _MODEL_ERROR
    if _MODEL is not None:
        return _MODEL
    if _MODEL_ERROR is not None:
        return None
    current = package_status()
    if not current["cached"] or current["snapshot"] is None:
        _MODEL_ERROR = "Sesli dinleme paketi yerel önbellekte yok; önce paketi indirin."
        return None
    try:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS

        _MODEL = ChatterboxMultilingualTTS.from_local(
            current["snapshot"], device=_device()
        )
        return _MODEL
    except Exception as exc:  # pragma: no cover - ortam bağımlı
        _MODEL_ERROR = f"{type(exc).__name__}: {exc}"
        return None


def is_available() -> bool:
    """Paket yerel önbellekte mi? Model yüklemesi yapmaz."""
    return package_status()["cached"]


MAX_CHARS_PER_CHUNK = 700


def split_text(text: str, max_chars: int = MAX_CHARS_PER_CHUNK) -> list[str]:
    """Uzun metni modelin konum gömme sınırına güvenli parçalara böler.

    Bölme cümle sınırını korur; tek bir cümle eşiği aşarsa kelime
    sınırından kesilir. Boş parçalar döndürülmez.
    """
    value = " ".join(str(text or "").split())
    if not value:
        return []
    if len(value) <= max_chars:
        return [value]

    chunks: list[str] = []
    current = ""
    for sentence in re.split(r"(?<=[.!?])\s+", value):
        for word in sentence.split(" "):
            candidate = f"{current} {word}".strip()
            if current and len(candidate) > max_chars:
                chunks.append(current)
                current = word
            else:
                current = candidate
        if current and len(current) >= max_chars * 0.8:
            chunks.append(current)
            current = ""
    if current:
        chunks.append(current)
    return [chunk for chunk in chunks if chunk]


def _generate_chunk(model, text: str, language_id: str) -> np.ndarray:
    wav = model.generate(
        text,
        language_id=language_id,
        audio_prompt_path=None,  # telif güvenli: klonlama yok
        exaggeration=0.5,
        cfg_weight=0.5,
        temperature=0.8,
    )
    wav_np = wav.squeeze(0).detach().cpu().numpy()
    if wav_np.ndim == 1:
        wav_np = wav_np.reshape(-1, 1)
    return wav_np


def synthesize(text: str, output_path: Path, language_id: str = "tr") -> bool:
    """Metni WAV dosyasına çevirir. Başarılıysa True döner.

    Uzun metinler parçalanıp ayrı ayrı üretilir ve kısa bir sessizlikle
    birleştirilir; böylece modelin ``index out of range`` hatası oluşmaz.
    language_id varsayılan 'tr' (Türkçe). audio_prompt_path kullanılmaz
    (ses klonlama / telif riski yok). Oynatma hızı bu dosyaya işlenmez;
    tarayıcıda ayarlanır, Perth watermark korunur.
    """
    model = get_model()
    if model is None:
        return False
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        pieces = [_generate_chunk(model, chunk, language_id) for chunk in split_text(text)]
        if not pieces:
            return False
        if len(pieces) > 1:
            silence = np.zeros((int(model.sr * 0.12), 1), dtype=pieces[0].dtype)
            parts: list[np.ndarray] = []
            for index, piece in enumerate(pieces):
                parts.append(piece)
                if index < len(pieces) - 1:
                    parts.append(silence)
            wav_np = np.concatenate(parts, axis=0)
        else:
            wav_np = pieces[0]
        # soundfile WAV olarak yazar (torchcodec gerektirmez).
        sf.write(str(output_path), wav_np, model.sr, subtype="PCM_16")
        return output_path.is_file() and output_path.stat().st_size > 0
    except Exception:
        return False


def status() -> dict:
    package = package_status()
    return {
        "available": package["cached"],
        "model": "ChatterboxMultilingualTTS",
        "device": _device(),
        "language": "tr",
        "model_loaded": _MODEL is not None,
        "error": _MODEL_ERROR,
        **package,
        "voice_cloning": False,
        "note": (
            "Ses klonlama kapalı (telif güvenli). Perth watermark içerir. "
            "Hız ayarı yalnızca oynatmada uygulanır; WAV değiştirilmez."
        ),
    }
