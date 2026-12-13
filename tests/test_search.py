import json
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from benchmarks.run import evaluate
from pharmasearch import Catalog

DEMO = Path(__file__).resolve().parents[1] / "examples" / "catalog.json"


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = Catalog.load(DEMO)

    def test_scenario_contracts(self):
        report = evaluate()
        self.assertEqual((report["decisions"], report["matrix"]), (36, 384))
        self.assertEqual(len(report["groups"]), 12)
        self.assertEqual(set(report["groups"].values()), {32})
        self.assertEqual(report["failed"], [])

    def test_exact_and_explanation(self):
        result = self.index.search("Zefalyne 25mg cp")
        self.assertEqual(result.selected_id, "a25")
        self.assertEqual(result.candidates[0].evidence, ("brand", "form", "strength"))
        self.assertEqual(result.candidates[0].review, ())
        self.assertEqual(result.excluded_total, 3)
        self.assertEqual(
            {r.id: r.conflicts for r in result.excluded},
            {"a25s": ("form",), "a25x": ("form",), "a50": ("strength",)},
        )

    def test_get_source_label(self):
        item = self.index.get("c25")
        self.assertEqual(item.ingredients[0].label, "25 µg")
        self.assertEqual(item.name, "Navoryl")
        with self.assertRaises(KeyError):
            self.index.get("missing")

    def test_ingredient_and_alias(self):
        for name in ("noravella", "Zefalina", "noravelle"):
            result = self.index.search(name + " 25mg cp")
            self.assertEqual(result.selected_id, "a25")
        self.assertIn("synonym", self.index.search("noravella 25mg cp").candidates[0].evidence)

    def test_ambiguity_before_limit(self):
        result = self.index.search("Zefalyne", limit=1)
        self.assertEqual(
            (result.status, result.total, len(result.candidates)), ("ambiguous", 4, 1)
        )
        self.assertIsNone(result.selected_id)
        self.assertEqual(result.candidates[0].review, ("missing_form", "missing_strength"))

    def test_incomplete_even_if_unique(self):
        for text in (
            "Lunexil",
            "Lunexil 10 mg/ml",
            "Navoryl capsule",
            "Duovela",
            "noravelle + sovalune capsule",
        ):
            with self.subTest(text=text):
                result = self.index.search(text)
                self.assertEqual(result.status, "review")
                self.assertIsNone(result.selected_id)

    def test_unbound_combination(self):
        self.assertEqual(self.index.search("Duovela 25mg capsule").status, "incompatible")
        self.assertEqual(self.index.search("Duovela 25/5mg capsule").status, "invalid")

    def test_bind_strength_to_each_name(self):
        for text in (
            "noravelle 25mg + sovalune 5mg capsule",
            "sovalune 5mg+noravella 25mg gélule",
        ):
            self.assertEqual(self.index.search(text).selected_id, "duo")
        for text in (
            "noravelle 5mg + sovalune 25mg capsule",
            "noravelle 25mg capsule",
            "noravelle 25mg + missing 5mg capsule",
            "noravella 25mg + noravelle 5mg capsule",
        ):
            with self.subTest(text=text):
                self.assertEqual(self.index.search(text).status, "incompatible")

    def test_mismatched_dimensions(self):
        for text in (
            "Lunexil 10mg suspension buvable",
            "Lunexil 10mg/ml sirop",
            "Orphelune 1% w/v cream",
            "Navoryl 25mg gélule",
            "Zefalyne 25iu cp",
            "Zefalyne 25mg comprimé effervescent",
        ):
            self.assertEqual(self.index.search(text).status, "incompatible")
        self.assertEqual(self.index.search("Orphelune 1% w/w crème").selected_id, "d1")

    def test_spelling_never_selected(self):
        for name in ("zefaylne", "xefalyne", "zefalyn", "zefalynes"):
            query = name + " 25mg cp"
            with self.subTest(name=name):
                result = self.index.search(query)
                self.assertIsNone(result.selected_id)
                self.assertEqual(result.status, "review")
                self.assertEqual(result.candidates[0].id, "a25")
                self.assertEqual(self.index.search(query, fuzzy=False).status, "unknown")
        self.assertEqual(self.index.search("xefalyne 27mg cp").status, "incompatible")

    def test_exact_conflict_never_replaced_by_similar_word(self):
        data = json.loads(DEMO.read_text(encoding="utf-8"))
        data["products"].append(
            {
                "id": "other",
                "name": "Zefalynea",
                "form": "tablet",
                "ingredients": [{"name": "lunarique", "strength": "35 mg"}],
            }
        )
        catalog = Catalog(data)
        self.assertEqual(catalog.search("Zefalyne 35mg cp").status, "incompatible")

    def test_stable_ranking_and_ties(self):
        data = json.loads(DEMO.read_text(encoding="utf-8"))
        data["products"].append(
            {
                "id": "other",
                "name": "Lunarique",
                "aliases": ["Zefalyne"],
                "form": "tablet",
                "ingredients": [{"name": "orlana", "strength": "25 mg"}],
            }
        )
        text = "Zefalyne 25 mg cp"
        first = Catalog(data).search(text)
        data["products"].reverse()
        self.assertEqual(first, Catalog(data).search(text))
        self.assertEqual(first.status, "ambiguous")
        self.assertIsNone(first.selected_id)
        self.assertEqual([c.id for c in first.candidates], ["a25", "other"])

    def test_separate_catalogues(self):
        data = json.loads(DEMO.read_text(encoding="utf-8"))
        data["products"] = data["products"][-1:]
        local = Catalog(data)
        data["products"].clear()
        self.assertEqual(local.search("#a25").status, "unknown")
        self.assertEqual(self.index.search("#a25").selected_id, "a25")
        self.assertEqual(local.get("c25").name, "Navoryl")

    def test_invalid_options(self):
        for kwargs in ({"limit": 0}, {"limit": 101}, {"limit": True}, {"fuzzy": "yes"}):
            with self.assertRaises(ValueError):
                self.index.search("Lunexil", **kwargs)

    def test_no_external_requests_or_raw_query(self):
        with (
            patch("socket.socket", side_effect=AssertionError),
            patch("builtins.open", side_effect=AssertionError),
        ):
            for text in ("zzqprivatesentinel", "zzqprivatesentinel 2#"):
                result = self.index.search(text)
                self.assertIsNone(result.selected_id)
                self.assertNotIn("zzqprivatesentinel", json.dumps(asdict(result)))
