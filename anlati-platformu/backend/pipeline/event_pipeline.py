"""Olay işleme hattı komut satırı ve orkestrasyonu (GÖREV 10).

Kullanım:
    python backend/pipeline/event_pipeline.py status <event_id>
    python backend/pipeline/event_pipeline.py run <event_id> [--template mantik]
    python backend/pipeline/event_pipeline.py approve <event_id> <adim> [--note "..."]

``run`` her çağrıda yalnızca bir adım çalıştırır ve durur. Onay dosyası
``approval-queue/pipeline/<event_id>/<NN>-<adim>.json`` altına ``pending``
olarak yazılır; ``approve`` komutu bu dosyayı ``approved`` yapar. Bir sonraki
adım ancak önceki adım onaylandıktan sonra başlatılabilir.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from pipeline.steps import STEPS, STEP_FUNCTIONS  # noqa: E402

PROJECT_ROOT = BACKEND_DIR.parent
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


class PipelineError(RuntimeError):
    """Onay sırası veya yerel kayıt eksikliği gibi akış hataları."""


class Pipeline:
    def __init__(self, root: Path | str | None = None, templates_dir: Path | str | None = None):
        self.root = Path(root) if root else PROJECT_ROOT
        self.templates_dir = Path(templates_dir) if templates_dir else TEMPLATES_DIR

    @staticmethod
    def safe_id(event_id: str) -> str:
        return re.sub(r"[^A-Za-z0-9_-]+", "_", str(event_id)).strip("_") or "bilinmeyen"

    def artifacts_dir(self, event_id: str) -> Path:
        return self.root / "backend" / "pipeline" / "artifacts" / self.safe_id(event_id)

    def queue_dir(self, event_id: str) -> Path:
        return self.root / "approval-queue" / "pipeline" / self.safe_id(event_id)

    def _step_file(self, event_id: str, step: str) -> Path:
        if step not in STEPS:
            raise PipelineError(f"Bilinmeyen adım: {step}")
        index = STEPS.index(step) + 1
        return self.queue_dir(event_id) / f"{index:02d}-{step}.json"

    def _relative(self, path: Path) -> str:
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def _load_record(self, event_id: str) -> dict[str, Any]:
        source = (
            self.root
            / "backend"
            / "data-model"
            / "approved"
            / f"{self.safe_id(event_id)}.json"
        )
        if not source.exists():
            raise PipelineError(f"Onaylı kayıt bulunamadı: {source}")
        return json.loads(source.read_text(encoding="utf-8"))

    def status(self, event_id: str) -> list[dict[str, Any]]:
        states: list[dict[str, Any]] = []
        for index, step in enumerate(STEPS, start=1):
            path = self._step_file(event_id, step)
            if path.exists():
                data = json.loads(path.read_text(encoding="utf-8"))
                state = str(data.get("status", "bilinmiyor"))
                approved_at = data.get("approved_at")
                note = data.get("onay_notu")
            else:
                state = "bekliyor"
                approved_at = None
                note = None
            states.append(
                {
                    "sira": index,
                    "adim": step,
                    "status": state,
                    "approved_at": approved_at,
                    "onay_notu": note,
                    "onay_dosyasi": self._relative(path),
                }
            )
        return states

    def run(self, event_id: str, *, template: str | None = None) -> dict[str, Any]:
        """Sıradaki adımı çalıştırır; onay bekleyen varsa durur."""
        states = self.status(event_id)
        pending = [item for item in states if item["status"] == "pending"]
        if pending:
            raise PipelineError(
                f"Onay bekliyor: {pending[0]['adim']}. Önce approve komutunu çalıştırın."
            )
        upcoming = next((item for item in states if item["status"] != "approved"), None)
        if upcoming is None:
            return {
                "tamamlandi": True,
                "kayit_id": event_id,
                "mesaj": "Tüm adımlar onaylandı; editör kuyruğunda. Yayın yapılmadı.",
            }
        blockers = [
            item["adim"]
            for item in states
            if item["sira"] < upcoming["sira"] and item["status"] != "approved"
        ]
        if blockers:
            raise PipelineError(f"Önceki adımlar onaylanmadı: {', '.join(blockers)}")

        step = upcoming["adim"]
        record = self._load_record(event_id)
        context: dict[str, Any] = {
            "root": self.root,
            "templates_dir": self.templates_dir,
            "template": template,
        }
        output = STEP_FUNCTIONS[step](record, context)

        artifacts = self.artifacts_dir(event_id)
        artifacts.mkdir(parents=True, exist_ok=True)
        index = STEPS.index(step) + 1
        artifact_path = artifacts / f"{index:02d}-{step}.json"
        artifact = {
            "kayit_id": event_id,
            "adim": step,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "output": output,
        }
        artifact_path.write_text(
            json.dumps(artifact, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        approval_path = self._step_file(event_id, step)
        approval_path.parent.mkdir(parents=True, exist_ok=True)
        approval = {
            "kayit_id": event_id,
            "adim": step,
            "status": "pending",
            "created_at": artifact["created_at"],
            "artifact": self._relative(artifact_path),
            "approved_at": None,
            "onay_notu": None,
        }
        approval_path.write_text(
            json.dumps(approval, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        next_step = STEPS[index] if index < len(STEPS) else None
        return {
            "tamamlandi": False,
            "kayit_id": event_id,
            "adim": step,
            "status": "pending",
            "artifact": self._relative(artifact_path),
            "onay_dosyasi": self._relative(approval_path),
            "sonraki_adim": next_step,
            "mesaj": (
                f"'{step}' adımı tamamlandı ve onaya sunuldu. "
                + (f"Sıradaki adım: {next_step}." if next_step else "Pipe hattı tamamlandı.")
            ),
        }

    def approve(self, event_id: str, step: str, note: str = "") -> dict[str, Any]:
        path = self._step_file(event_id, step)
        if not path.exists():
            raise PipelineError(f"Adım henüz çalıştırılmadı: {step}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("status") == "approved":
            raise PipelineError(f"Adım zaten onaylı: {step}")
        index = STEPS.index(step)
        for earlier in self.status(event_id)[:index]:
            if earlier["status"] != "approved":
                raise PipelineError(f"Önce onaylanmalı: {earlier['adim']}")
        data["status"] = "approved"
        data["approved_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        data["onay_notu"] = note.strip() or "kullanıcı onayı"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return {
            "kayit_id": event_id,
            "adim": step,
            "status": "approved",
            "onay_dosyasi": self._relative(path),
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hafıza olay işleme hattı")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("status", "run", "approve"):
        child = subparsers.add_parser(command)
        child.add_argument("event_id")
        child.add_argument("--root", type=Path, default=PROJECT_ROOT)
        if command == "run":
            child.add_argument("--template", default=None)
            child.add_argument("--templates", type=Path, default=TEMPLATES_DIR)
        if command == "approve":
            child.add_argument("step", choices=STEPS)
            child.add_argument("--note", default="")
    args = parser.parse_args(argv)
    pipeline = Pipeline(root=args.root, templates_dir=getattr(args, "templates", TEMPLATES_DIR))

    try:
        if args.command == "status":
            result: Any = pipeline.status(args.event_id)
        elif args.command == "run":
            result = pipeline.run(
                args.event_id,
                template=getattr(args, "template", None),
            )
        else:
            result = pipeline.approve(args.event_id, args.step, getattr(args, "note", ""))
    except (PipelineError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"hata": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
