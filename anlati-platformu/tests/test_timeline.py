"""Zaman çizelgesi testleri: sıralama, benzerlik, anonimleştirme, referanslar."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from timeline.sorter import sort_records  # noqa: E402
from timeline.similarity import similarity_score, is_similar  # noqa: E402
from timeline.anonymizer import anonymize_record, IdentityLeak  # noqa: E402
from timeline.reference_builder import (  # noqa: E402
    build_references,
    SIMILAR_EVENTS_LABEL,
    RELATED_CONCEPTS_LABEL,
)
from timeline.graph_api import build_graph  # noqa: E402


def make_record(
    record_id: str,
    begin: str,
    place: str,
    actors: list[str],
    discipline: str,
    record_type: str = "E5_Event",
    anonymized: bool = False,
) -> dict:
    return {
        "id": record_id,
        "type": record_type,
        "title": record_id,
        "time_span": {"begin": begin, "end": begin},
        "actors": actors,
        "place": place,
        "discipline": discipline,
        "anonymized": anonymized,
        "core_sentence": f"{record_id} anlatısı",
        "detail_sentences": [f"{record_id} detayı"],
    }


class SorterTests(unittest.TestCase):
    def test_chronological_order(self) -> None:
        records = [
            make_record("c", "1900", "X", [], "tarih"),
            make_record("a", "1450", "X", [], "tarih"),
            make_record("b", "bilinmiyor", "X", [], "tarih"),
        ]
        self.assertEqual(
            [record["id"] for record in sort_records(records)], ["a", "c", "b"]
        )


class SimilarityTests(unittest.TestCase):
    def test_full_match_score(self) -> None:
        a = make_record("a", "1450", "Mainz", ["Gutenberg"], "tarih")
        b = make_record("b", "1480", "Mainz", ["Gutenberg"], "tarih")
        self.assertEqual(similarity_score(a, b), 1.0)
        self.assertTrue(is_similar(a, b))

    def test_unrelated_score_below_threshold(self) -> None:
        a = make_record("a", "1450", "Mainz", ["Gutenberg"], "tarih")
        b = make_record("b", "1900", "Paris", ["Baskasi"], "felsefe")
        self.assertEqual(similarity_score(a, b), 0.0)
        self.assertFalse(is_similar(a, b))

    def test_anonymous_actors_not_compared(self) -> None:
        a = make_record("a", "1450", "Mainz", ["Gizli"], "tarih", anonymized=True)
        b = make_record("b", "1450", "Mainz", ["Gizli"], "tarih")
        self.assertEqual(similarity_score(a, b), 0.7)


class AnonymizerTests(unittest.TestCase):
    def test_identity_fields_masked(self) -> None:
        record = make_record("a", "1450", "Mainz", ["Gizli Kisi"], "tarih")
        record.update(
            {
                "anonymized": True,
                "title": "Gizli Baslik",
                "core_sentence": "Gizli cumle",
                "detail_sentences": ["Gizli detay"],
                "source_url": "https://example.org/ornek",
            }
        )
        masked = anonymize_record(record)
        self.assertEqual(masked["title"], "[anonim]")
        self.assertEqual(masked["actors"], ["[anonim]"])
        self.assertEqual(masked["core_sentence"], "[anonim]")
        self.assertEqual(masked["detail_sentences"], ["[anonim]"])
        self.assertEqual(record["title"], "Gizli Baslik")

    def test_leak_detected(self) -> None:
        record = make_record("a", "1450", "X", ["Gizli"], "tarih", anonymized=True)
        record["source_url"] = "https://example.org/Gizli"
        with self.assertRaises(IdentityLeak):
            anonymize_record(record)

    def test_non_anonymous_unchanged(self) -> None:
        record = make_record("a", "1450", "X", ["Aktoer"], "tarih")
        self.assertEqual(anonymize_record(record), record)


class ReferenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = make_record("base", "1450", "Mainz", ["Gutenberg"], "tarih")

    def test_two_separate_lists(self) -> None:
        candidates = [
            make_record("e1", "1450", "Mainz", ["Gutenberg"], "tarih"),
            make_record("k1", "1450", "Mainz", ["Gutenberg"], "tarih", "E55_Type"),
            make_record("uzak", "1900", "Paris", ["X"], "felsefe"),
        ]
        refs = build_references(self.base, candidates)
        self.assertEqual(refs["status"], "pending")
        self.assertEqual([item["id"] for item in refs[SIMILAR_EVENTS_LABEL]], ["e1"])
        self.assertEqual([item["id"] for item in refs[RELATED_CONCEPTS_LABEL]], ["k1"])

    def test_graph_builds_edges_from_both_lists(self) -> None:
        refs = {
            "id": "base",
            "record_id": "base",
            "Benzer Olaylar": [{"id": "e1", "score": 0.8}],
            "İlgili Kavramlar": [{"id": "k1", "score": 0.7}],
        }
        graph = build_graph(
            [
                self.base,
                make_record("e1", "1450", "Mainz", [], "tarih"),
                make_record("k1", "1450", "Mainz", [], "tarih", "E55_Type"),
                refs,
            ]
        )
        self.assertEqual(len(graph["edges"]), 2)


if __name__ == "__main__":
    unittest.main()
