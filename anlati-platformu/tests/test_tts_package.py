"""Sesli dinleme paketinin tek seferde indirilmesi ve yerel önbellek testleri."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from tts import chatterbox_tts as tts  # noqa: E402


def fake_files(snapshot: Path) -> None:
    snapshot.mkdir(parents=True, exist_ok=True)
    for name in tts.PACKAGE_FILES:
        (snapshot / name).write_bytes(b"yerel-dogrulama")


class TtsPackageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.snapshot = self.root / "snapshot"
        self.marker = self.root / "package.json"

    def test_existing_cache_is_used_without_download(self) -> None:
        fake_files(self.snapshot)
        with (
            patch.object(tts, "PACKAGE_MARKER", self.marker),
            patch.object(tts, "_PACKAGE_ERROR", None),
            patch.object(tts, "_local_snapshot", return_value=self.snapshot),
            patch("huggingface_hub.snapshot_download") as download,
        ):
            state = tts.status()
            self.assertFalse(state["download_required"])
            self.assertTrue(state["package_ready"])
            tts.prepare_package()
            download.assert_not_called()

    def test_prepare_downloads_once_then_uses_local_cache(self) -> None:
        def download_once(**kwargs):
            self.assertFalse(kwargs["local_files_only"])
            self.assertEqual(kwargs["allow_patterns"], list(tts.PACKAGE_FILES))
            fake_files(self.snapshot)
            return str(self.snapshot)

        with (
            patch.object(tts, "PACKAGE_MARKER", self.marker),
            patch.object(tts, "_PACKAGE_ERROR", None),
            patch.object(
                tts,
                "_local_snapshot",
                side_effect=[None, self.snapshot, self.snapshot, self.snapshot],
            ),
            patch("huggingface_hub.snapshot_download", side_effect=download_once) as download,
        ):
            first = tts.prepare_package()
            self.assertTrue(first["package_ready"])
            self.assertFalse(first["download_required"])
            second = tts.prepare_package()
            self.assertTrue(second["package_ready"])
            self.assertEqual(download.call_count, 1)
            self.assertTrue(self.marker.is_file())

    def test_long_text_is_split_without_losing_words(self) -> None:
        text = "Kısa cümle. " * 200
        chunks = tts.split_text(text, max_chars=100)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 100 for chunk in chunks))
        self.assertEqual(
            " ".join(text.split()).split(),
            [word for chunk in chunks for word in chunk.split()],
        )


if __name__ == "__main__":
    unittest.main()
