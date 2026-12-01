"""Servis katmanı testleri: şema, depo, metrik raporu ve uç noktalar."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from api import complaints, main, metrics_report, popularity, storage, suggestions  # noqa: E402
from api.schemas import ComplaintIn, FeedbackIn, PopularityIn, SuggestionIn  # noqa: E402


def sample(**overrides: object) -> dict:
    payload = {
        "clarity": 5,
        "progressive_access": 4,
        "comment": "Kaydırma akıcı, detaylar net.",
        "consent": True,
        "page": "/",
    }
    payload.update(overrides)
    return payload


class FeedbackSchemaTest(unittest.TestCase):
    def test_accepts_valid_payload(self) -> None:
        parsed = FeedbackIn(**sample())
        self.assertEqual(parsed.clarity, 5)
        self.assertTrue(parsed.consent)

    def test_rejects_out_of_range_and_missing_consent(self) -> None:
        with self.assertRaises(ValidationError):
            FeedbackIn(**sample(clarity=6))
        with self.assertRaises(ValidationError):
            FeedbackIn(**sample(consent=False))
        with self.assertRaises(ValidationError):
            FeedbackIn(**sample(ip="127.0.0.1"))

    def test_comment_is_trimmed(self) -> None:
        self.assertEqual(FeedbackIn(**sample(comment="  merhaba  ")).comment, "merhaba")


class StorageTest(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_append_and_list_without_identity_fields(self) -> None:
        first = storage.append_feedback(sample(), root=self.root)
        second = storage.append_feedback(sample(clarity=3), root=self.root)
        records = storage.list_feedback(root=self.root)
        self.assertEqual(len(records), 2)
        self.assertNotEqual(first["id"], second["id"])
        for record in records:
            for forbidden in ("ip", "email", "user_agent", "name"):
                self.assertNotIn(forbidden, record)
            self.assertTrue(record["consent"])
            self.assertEqual(record["postgres"]["status"], "devre-disi")


class MetricsReportTest(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        storage.append_feedback(sample(clarity=5, progressive_access=5, comment="mobil kaydırma iyi"), root=self.root)
        storage.append_feedback(sample(clarity=3, progressive_access=1, comment="detay biraz zor"), root=self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_aggregation_and_theme_detection(self) -> None:
        metrics = metrics_report.build_metrics(root=self.root)
        self.assertEqual(metrics["total"], 2)
        self.assertEqual(metrics["averages"]["clarity"], 4.0)
        self.assertEqual(metrics["averages"]["progressive_access"], 3.0)
        self.assertEqual(metrics["distribution"]["clarity"]["5"], 1)
        self.assertEqual(metrics["distribution"]["progressive_access"]["1"], 1)
        self.assertGreaterEqual(metrics["comment_count"], 1)
        themes = {item["theme"] for item in metrics["themes"]}
        self.assertIn("mobil deneyim", themes)
        self.assertIn("kademeli erişim", themes)

    def test_reports_written_and_regenerated(self) -> None:
        result = metrics_report.write_reports(root=self.root)
        self.assertEqual(result["json"], "latest.json")
        self.assertTrue(result["markdown"].endswith(".md"))
        latest = json.loads((self.root / "docs" / "metrics" / "latest.json").read_text(encoding="utf-8"))
        self.assertEqual(latest["total"], 2)
        markdown = (self.root / "docs" / "metrics" / result["markdown"]).read_text(encoding="utf-8")
        self.assertIn("Anlaşılırlık dağılımı", markdown)
        self.assertNotIn("mobil kaydırma iyi", markdown)  # ham yorum yazılmaz
        metrics_report.write_reports(root=self.root)
        self.assertEqual(len(list((self.root / "docs" / "metrics").glob("*.md"))), 1)


class SuggestionTest(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        roles = {
            "roles": {
                "katkici": {"can": ["suggestion:create"], "cannot": []},
                "editor": {"can": ["suggestion:review"], "cannot": []},
                "denetci": {"can": ["queue:approve-record"], "cannot": []},
            }
        }
        path = self.root / "backend" / "data" / "roles.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(roles, ensure_ascii=False), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_suggestion_written_to_queue(self) -> None:
        payload = SuggestionIn(
            title="Başlık düzeltmesi",
            suggestion_type="duzeltme",
            summary="Ana sayfadaki tarih aralığı güncellenmeli.",
            related_record_id="organon-mo4",
            role="katkici",
            consent=True,
            page="/",
        )
        saved = suggestions.append_suggestion(payload.model_dump(), root=self.root)
        self.assertEqual(saved["status"], "pending")
        self.assertTrue(saved["queue_path"].startswith("approval-queue/suggestions/"))
        queue_file = self.root / saved["queue_path"]
        self.assertTrue(queue_file.exists())
        data = json.loads(queue_file.read_text(encoding="utf-8"))
        self.assertEqual(data["status"], "pending")
        self.assertEqual(data["related_record_id"], "organon-mo4")
        self.assertNotIn("ip", data)


class AppEndpointTest(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        roles = self.root / "backend" / "data" / "roles.json"
        roles.parent.mkdir(parents=True, exist_ok=True)
        roles.write_text(json.dumps({"roles": {"katkici": {}, "editor": {}, "denetci": {}}}), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_routes_and_direct_calls(self) -> None:
        paths = {route.path for route in main.app.routes}
        for path in (
            "/health",
            "/api/feedback",
            "/api/metrics",
            "/api/metrics/report",
            "/api/suggestions",
            "/api/complaints",
            "/api/popularity",
        ):
            self.assertIn(path, paths)
        with patch.object(main, "PROJECT_ROOT", self.root):
            self.assertEqual(main.health()["status"], "ok")
            created = main.create_feedback(FeedbackIn(**sample()))
            self.assertEqual(created.status, "kaydedildi")
            self.assertTrue(created.report.endswith(".md"))
            self.assertEqual(main.read_metrics()["total"], 1)
            self.assertTrue(main.regenerate_report()["markdown"].endswith(".md"))
            sug = main.create_suggestion(
                SuggestionIn(
                    title="Test önerisi",
                    suggestion_type="kaynak",
                    summary="Kaynak açıklaması daha görünür olmalı.",
                    role="katkici",
                    consent=True,
                    page="/event/organon-mo4",
                )
            )
            self.assertEqual(sug.status, "pending")
            self.assertTrue((self.root / sug.queue_path).exists())
            cmp = main.create_complaint(
                ComplaintIn(
                    complainant_name="Test",
                    complainant_email="test@example.com",
                    relation="hak-sahibi",
                    target="organon-mo4",
                    complaint_type="telif",
                    description="Bu kayıt örnek bir telif şikayeti açıklamasıdır.",
                    good_faith=True,
                    authority=True,
                    consent=True,
                )
            )
            self.assertEqual(cmp.status, "pending")
            self.assertTrue((self.root / cmp.queue_path).exists())
            pop = main.record_popularity(
                PopularityIn(
                    record_id="fransiz-1789",
                    event="view",
                    installation_id="123e4567-e89b-42d3-a456-426614174000",
                    time_bucket="2026-11-29T00",
                )
            )
            self.assertTrue(pop.recorded)
            self.assertEqual(main.read_popularity()["total"], 1)
            self.assertNotIn("ip", popularity.summarize(root=self.root))


if __name__ == "__main__":
    unittest.main()
