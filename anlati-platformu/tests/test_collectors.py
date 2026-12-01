"""Toplayıcı testleri: --confirm kapısı ve yönlendirme kuralları.

Bu testler hiçbir zaman ağ isteği yapmaz; yalnızca bayraksız CLI çağrıları
ve yerel kayıt üretimi kullanır. Kuyruk yazımları geçici dizinlere yöneltilir.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
BACKEND = PROJECT_ROOT / "backend"
COLLECTORS_DIR = BACKEND / "collectors"
sys.path.insert(0, str(COLLECTORS_DIR))

import base_collector  # noqa: E402


class DummyCollector(base_collector.BaseCollector):
    name = "dummy"

    def fetch(self, query: str, limit: int) -> list[dict]:
        return []

    def normalize(self, raw: dict) -> dict:
        return raw


class SourceScopeTests(unittest.TestCase):
    """Yayın hattı yalnızca tr.wikipedia.org istemcisini kullanır.

    Onaylanmamış yabancı/üçüncü taraf toplayıcılar GitHub tesliminden
    çıkarıldı; bu test temizliğin geri dönmesini engeller.
    """

    REMOVED_COLLECTORS = (
        "internet_archive.py",
        "europeana.py",
        "openverse.py",
        "persee.py",
        "doaj.py",
        "olh.py",
        "wikipedia_collector.py",
    )

    def test_no_unapproved_collectors(self) -> None:
        for filename in self.REMOVED_COLLECTORS:
            with self.subTest(collector=filename):
                self.assertFalse((COLLECTORS_DIR / filename).exists())
        sources = sorted(
            path.name
            for path in COLLECTORS_DIR.glob("*.py")
            if path.name != "__init__.py"
        )
        self.assertEqual(sources, ["base_collector.py"])


class RoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.collector = DummyCollector(confirm=False)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.approval = root / "approval"
        self.tr_disi = root / "tr-disi"
        self.output = root / "output"

    def _record(self, license_value: str, language: str = "tr") -> dict:
        return self.collector.build_record(
            source_url="https://example.org/test",
            raw_license=license_value,
            raw_language=language,
            title="Örnek",
        )

    def test_source_url_is_required(self) -> None:
        with self.assertRaises(ValueError):
            self.collector.build_record(
                source_url="", raw_license="CC0", raw_language="tr", title="X"
            )

    def test_ambiguous_license_goes_to_approval_queue(self) -> None:
        with (
            patch.object(base_collector, "APPROVAL_DIR", self.approval),
            patch.object(base_collector, "TR_DISI_DIR", self.tr_disi),
            patch.object(base_collector, "OUTPUT_DIR", self.output),
        ):
            path = self.collector.route(self._record("belirsiz"))
        self.assertEqual(path.parent, self.approval)

    def test_foreign_language_goes_to_tr_disi(self) -> None:
        with (
            patch.object(base_collector, "APPROVAL_DIR", self.approval),
            patch.object(base_collector, "TR_DISI_DIR", self.tr_disi),
            patch.object(base_collector, "OUTPUT_DIR", self.output),
        ):
            path = self.collector.route(self._record("CC-BY", "fr"))
        self.assertEqual(path.parent, self.tr_disi)

    def test_clear_turkish_record_is_accepted(self) -> None:
        with (
            patch.object(base_collector, "APPROVAL_DIR", self.approval),
            patch.object(base_collector, "TR_DISI_DIR", self.tr_disi),
            patch.object(base_collector, "OUTPUT_DIR", self.output),
        ):
            path = self.collector.route(self._record("CC0"))
        self.assertEqual(path.parent, self.output / "dummy")

    def test_report_written_to_temp_dir(self) -> None:
        report_dir = Path(self.temp.name) / "reports"
        with patch.object(base_collector, "REPORT_DIR", report_dir):
            path = self.collector.write_report()
        self.assertEqual(path.parent, report_dir)
        self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
