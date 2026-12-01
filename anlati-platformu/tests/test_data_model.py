"""Veri modeli şema doğrulama testleri (standart unittest)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
BACKEND = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND / "data-model"))

import validators  # noqa: E402

FIXTURES = TESTS_DIR / "fixtures"


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class SchemaValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.schema = validators.load_schema()
        self.required = set(self.schema["required"])

    def test_all_fixtures_have_required_fields(self) -> None:
        for name in sorted(FIXTURES.glob("*.json")):
            with self.subTest(fixture=name.name):
                data = load_fixture(name.name)
                self.assertFalse(self.required - set(data))

    def test_all_fixtures_validate_against_schema(self) -> None:
        for name in sorted(FIXTURES.glob("*.json")):
            with self.subTest(fixture=name.name):
                data = load_fixture(name.name)
                self.assertEqual(validators.validate_event(data, self.schema), [])

    def test_core_sentence_length_limit(self) -> None:
        data = load_fixture("pd_sample.json")
        data["core_sentence"] = "x" * 401
        errors = validators.validate_event(data, self.schema)
        self.assertTrue(any("too long" in error for error in errors))

    def test_invalid_license_rejected(self) -> None:
        data = load_fixture("pd_sample.json")
        data["license"] = "bilinmeyen-lisans"
        errors = validators.validate_event(data, self.schema)
        self.assertTrue(any("license" in error for error in errors))

    def test_ambiguous_record_needs_approval(self) -> None:
        data = load_fixture("unclear_sample.json")
        self.assertTrue(validators.requires_approval(data))
        self.assertTrue(
            any(
                "onay" in error
                for error in validators.validate_for_publication(data, self.schema)
            )
        )

    def test_public_domain_record_does_not_need_approval(self) -> None:
        data = load_fixture("pd_sample.json")
        self.assertFalse(validators.requires_approval(data))
        self.assertEqual(validators.validate_for_publication(data, self.schema), [])

    def test_approved_records_have_source_backed_detail_sentences(self) -> None:
        approved = PROJECT_ROOT / "backend" / "data-model" / "approved"
        for path in sorted(approved.glob("*.json")):
            if path.name.startswith("refs-"):
                continue
            with self.subTest(record=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                sentences = data.get("detail_sentences", [])
                self.assertGreater(len(sentences), 0)
                self.assertLessEqual(len(sentences), 50)
                self.assertEqual(len({s.strip().lower() for s in sentences}), len(sentences))
                attribution = data.get("attribution_text", "")
                self.assertIn("oldid=", attribution)
                self.assertIn("Bu içerik değiştirilerek kullanılmıştır", attribution)

    def test_approved_archive_keeps_baseline_and_din_quota(self) -> None:
        approved = PROJECT_ROOT / "backend" / "data-model" / "approved"
        records = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(approved.glob("*.json"))
            if not path.name.startswith("refs-")
        ]
        # Kademeli ekleme sürdüğü için taban 1000 kayıt korunur; üst sınır yok.
        self.assertGreaterEqual(len(records), 1000)
        self.assertGreaterEqual(
            sum(1 for item in records if item.get("discipline") == "din"), 100
        )


if __name__ == "__main__":
    unittest.main()
