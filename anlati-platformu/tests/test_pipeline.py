"""Pipeline testleri: adım sırası, onay kapısı, şablon ve çıktı üretimi."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from pipeline.event_pipeline import Pipeline, PipelineError  # noqa: E402
from pipeline.steps import STEPS  # noqa: E402


def _copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


class PipelineTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        # Gerekli yerel dosyaları izole test köküne kopyala.
        src = PROJECT_ROOT
        for name in (
            "backend/data-model/cidoc-mapping.json",
            "backend/license-checker/rules.yaml",
            "backend/data-model/approved/organon-mo4.json",
            "backend/data-model/approved/gobeklitepe-mo9600.json",
            "backend/data-model/approved/ilahi-komedya-1321.json",
        ):
            _copy_file(src / name, self.root / name)
        tmpl_src = src / "backend" / "pipeline" / "templates"
        tmpl_dst = self.root / "backend" / "pipeline" / "templates"
        tmpl_dst.mkdir(parents=True, exist_ok=True)
        for path in tmpl_src.glob("*.yaml"):
            shutil.copy2(path, tmpl_dst / path.name)
        self.pipeline = Pipeline(root=self.root, templates_dir=tmpl_dst)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_status_starts_waiting(self) -> None:
        states = self.pipeline.status("organon-mo4")
        self.assertEqual([item["adim"] for item in states], list(STEPS))
        self.assertTrue(all(item["status"] == "bekliyor" for item in states))

    def test_run_stops_at_pending_approval(self) -> None:
        result = self.pipeline.run("organon-mo4")
        self.assertEqual(result["adim"], "collect")
        self.assertEqual(result["status"], "pending")
        self.assertTrue((self.root / result["artifact"]).exists())
        self.assertTrue((self.root / result["onay_dosyasi"]).exists())
        with self.assertRaises(PipelineError):
            self.pipeline.run("organon-mo4")

    def test_full_sequence_requires_step_approval(self) -> None:
        for expected in STEPS:
            result = self.pipeline.run("organon-mo4")
            self.assertEqual(result["adim"], expected)
            artifact = json.loads((self.root / result["artifact"]).read_text(encoding="utf-8"))
            self.assertEqual(artifact["adim"], expected)
            self.assertIn("output", artifact)
            self.pipeline.approve("organon-mo4", expected, note="test onayı")
        done = self.pipeline.run("organon-mo4")
        self.assertTrue(done["tamamlandi"])
        self.assertNotIn("editor_queue", str(self.root / "backend" / "data-model" / "approved"))

    def test_cannot_approve_out_of_order(self) -> None:
        self.pipeline.run("organon-mo4")
        with self.assertRaises(PipelineError):
            self.pipeline.approve("organon-mo4", "license_check")

    def test_narrative_uses_discipline_template(self) -> None:
        self.pipeline.run("organon-mo4")
        self.pipeline.approve("organon-mo4", "collect")
        self.pipeline.run("organon-mo4")
        self.pipeline.approve("organon-mo4", "license_check")
        self.pipeline.run("organon-mo4")
        self.pipeline.approve("organon-mo4", "cidoc_map")
        result = self.pipeline.run("organon-mo4")
        self.assertEqual(result["adim"], "narrative_generate")
        artifact = json.loads((self.root / result["artifact"]).read_text(encoding="utf-8"))
        output = artifact["output"]
        self.assertEqual(output["sablon"], "mantik.yaml")
        self.assertEqual(output["disiplin"], "mantik")
        self.assertTrue(output["atif_zorunlu"])
        self.assertIn("Organon", output["anlati"]["oz"])

    def test_reference_build_uses_existing_builder(self) -> None:
        for step in ("collect", "license_check", "cidoc_map", "narrative_generate"):
            self.pipeline.run("organon-mo4")
            self.pipeline.approve("organon-mo4", step)
        result = self.pipeline.run("organon-mo4")
        self.assertEqual(result["adim"], "reference_build")
        artifact = json.loads((self.root / result["artifact"]).read_text(encoding="utf-8"))
        refs = artifact["output"]["referanslar"]
        self.assertIn("Benzer Olaylar", refs)
        self.assertIn("İlgili Kavramlar", refs)
        self.assertEqual(refs["record_id"], "organon-mo4")


if __name__ == "__main__":
    unittest.main()
