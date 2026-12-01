"""Anonim popülerlik sayacı: veri minimizasyonu ve tekrar engelleme."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from api import popularity  # noqa: E402
from api.schemas import PopularityIn  # noqa: E402

ALLOWED_FIELDS = {"record_id", "event", "installation_id", "time_bucket"}


def sample(**overrides: object) -> dict:
    payload = {
        "record_id": "fransiz-1789",
        "event": "view",
        "installation_id": "123e4567-e89b-42d3-a456-426614174000",
        "time_bucket": "2026-11-29T00",
    }
    payload.update(overrides)
    return payload


class PopularitySchemaTest(unittest.TestCase):
    def test_accepts_only_minimal_fields(self) -> None:
        parsed = PopularityIn(**sample())
        self.assertEqual(set(parsed.model_dump()), ALLOWED_FIELDS)
        self.assertEqual(parsed.event, "view")

    def test_rejects_identity_and_query_fields(self) -> None:
        for extra in (
            {"ip": "127.0.0.1"},
            {"query": "fransız devrimi"},
            {"user_agent": "test"},
            {"email": "a@example.com"},
            {"device_name": "Pixel 7"},
            {"location": "Istanbul"},
        ):
            with self.assertRaises(ValidationError):
                PopularityIn(**sample(**extra))

    def test_rejects_bad_values(self) -> None:
        for bad in (
            {"event": "search"},
            {"record_id": "../etc/passwd"},
            {"installation_id": "not-a-uuid"},
            {"time_bucket": "2026-11-29T00:30:12"},
        ):
            with self.assertRaises(ValidationError):
                PopularityIn(**sample(**bad))


class PopularityStorageTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_deduplication_and_summary(self) -> None:
        event = PopularityIn(**sample()).model_dump()
        first = popularity.append_event(event, root=self.root)
        second = popularity.append_event(dict(event), root=self.root)
        self.assertTrue(first["recorded"])
        self.assertFalse(second["recorded"])
        other = popularity.append_event(sample(event="open"), root=self.root)
        self.assertTrue(other["recorded"])

        lines = popularity.popularity_path(root=self.root).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        for line in lines:
            self.assertEqual(set(json.loads(line)), ALLOWED_FIELDS)

        summary = popularity.summarize(root=self.root)
        self.assertEqual(summary["counts"]["fransiz-1789"], {"view": 1, "open": 1})
        self.assertEqual(summary["total"], 2)
        self.assertIn("açık rıza", summary["privacy_note"])


if __name__ == "__main__":
    unittest.main()
