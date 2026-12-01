"""Lisans katmanı testleri. Hiçbir dış API çağrısı yapılmaz."""

from __future__ import annotations

import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
BACKEND = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND))

scanner = importlib.import_module("license-checker.scanner")
splitter = importlib.import_module("license-checker.wikipedia_license_splitter")
fsek = importlib.import_module("license-checker.fsek_checker")
ov = importlib.import_module("license-checker.openverse_verify")

FIXTURES = TESTS_DIR / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class RuleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = scanner.load_rules()

    def test_public_domain_auto_approved(self) -> None:
        data = load_fixture("pd_sample.json")
        self.assertEqual(data["license"], "public-domain")
        self.assertEqual(scanner.decide(data["license"], self.rules), "auto")

    def test_unclear_license_queued(self) -> None:
        data = load_fixture("unclear_sample.json")
        self.assertEqual(scanner.decide(data["license"], self.rules), "queue")

    def test_fair_use_license_queued(self) -> None:
        data = load_fixture("fair_use_sample.json")
        self.assertEqual(scanner.decide(data["license"], self.rules), "queue")

    def test_fsek_seventy_year_rule(self) -> None:
        public = fsek.check_fsek(1950, reference_year=2021, rules=self.rules)
        still_protected = fsek.check_fsek(1951, reference_year=2021, rules=self.rules)
        self.assertTrue(public.public_domain)
        self.assertEqual(public.license, "public-domain")
        self.assertFalse(still_protected.public_domain)
        self.assertEqual(still_protected.license, "belirsiz")

    def test_openverse_media_classification(self) -> None:
        cc0 = ov.verify_media("image", {"license": "cc0", "url": "https://x/1"})
        fair = ov.verify_media("image", {"license": "fair use", "url": "https://x/2"})
        self.assertEqual(cc0.decision, "auto")
        self.assertEqual(fair.decision, "queue")
        self.assertIsNotNone(fair.queue_target)


class WikipediaLicenseTests(unittest.TestCase):
    def test_pre_2023_text_is_cc_by_sa_3(self) -> None:
        data = load_fixture("wikipedia_pre2023.json")
        result = splitter.classify_text_license(data["revision_timestamp"])
        self.assertEqual(result.license, "CC-BY-SA-3.0")
        self.assertEqual(data["license"], result.license)
        self.assertTrue(result.license_verified)

    def test_post_2023_text_is_cc_by_sa_4(self) -> None:
        data = load_fixture("wikipedia_post2023.json")
        result = splitter.classify_text_license(data["revision_timestamp"])
        self.assertEqual(result.license, "CC-BY-SA-4.0")
        self.assertEqual(data["license"], result.license)
        self.assertTrue(result.license_verified)

    def test_boundary_date_is_4(self) -> None:
        result = splitter.classify_text_license("2023-06-07T00:00:00Z")
        self.assertEqual(result.license, "CC-BY-SA-4.0")

    def test_commons_fair_use_goes_to_queue(self) -> None:
        result = splitter.classify_media_license("fair-use")
        self.assertEqual(result.license, "fair-use")
        self.assertFalse(result.license_verified)
        self.assertEqual(
            result.queue_target, "approval-queue/wikipedia-fair-use/"
        )

    def test_commons_cc_by_requires_attribution(self) -> None:
        result = splitter.classify_media_license("CC-BY")
        self.assertEqual(result.decision if hasattr(result, "decision") else "auto", "auto")
        self.assertTrue(result.attribution_required)
        self.assertIsNone(result.queue_target)

    def test_fair_use_record_written_to_temp_queue(self) -> None:
        data = load_fixture("fair_use_sample.json")
        record = splitter.to_fair_use_record(
            data["file_name"],
            data["source_article"],
            data["license"],
            data["fair_use_reason"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(splitter, "FAIR_USE_DIR", Path(tmp)):
                path = splitter.write_to_fair_use_queue(record, "2026-11-22T00-00-00Z")
            self.assertTrue(path.exists())
            written = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(written["license"], "fair-use")
        self.assertEqual(written["status"], "pending")


if __name__ == "__main__":
    unittest.main()
