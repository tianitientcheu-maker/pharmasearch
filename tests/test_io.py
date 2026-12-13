import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from pharmasearch import Catalog, CorpusError
from pharmasearch.bdpm import read_cis

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "catalog.json"


class InputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.json"
        self.data = json.loads(DEMO.read_text(encoding="utf-8"))

    def test_file_errors(self):
        for text in ('{"schema":1,"schema":1}', "[]", "{", "[[" * 1000, '{"products":null}'):
            self.path.write_text(text, encoding="utf-8")
            with self.assertRaises(CorpusError):
                Catalog.load(self.path)
        self.path.write_bytes(b"\xff\xfe")
        with self.assertRaises(CorpusError):
            Catalog.load(self.path)

    def test_utf8_bom_and_limit(self):
        self.path.write_bytes(b"\xef\xbb\xbf" + DEMO.read_bytes())
        self.assertEqual(Catalog.load(self.path).corpus.version, "demo-1")
        with patch("pharmasearch.corpus.MAX_BYTES", 128), self.assertRaises(CorpusError):
            Catalog.load(self.path)

    def test_strict_root(self):
        for extra in (
            {"schema": True},
            {"schema": 2},
            {"source": " "},
            {"products": []},
            {"version": None},
            {"unknown": "value"},
            {"source": "a\nb"},
            {"version": "x" * 129},
        ):
            with self.assertRaises(CorpusError):
                Catalog(self.data | extra)

    def test_strict_row_and_duplicates(self):
        row = self.data["products"][0]
        for change in (
            {"id": "#id"},
            {"id": "a50"},
            {"id": "Upper"},
            {"form": "-"},
            {"form": None},
            {"name": "A1"},
            {"name": "Zefalyne 5mg"},
            {"name": "#only"},
            {"aliases": ["Zefalyne"]},
            {"aliases": "name"},
            {"name": "name cp"},
            {"ingredients": []},
            {"price": 1},
            {"ingredients": [row["ingredients"][0]] * 2},
            {"ingredients": [{"name": "bad", "strength": "0g"}]},
            {
                "ingredients": [
                    {"name": "Alpha", "strength": "1g", "aliases": ["Beta"]},
                    {"name": "beta", "strength": "1g"},
                ]
            },
        ):
            with (
                self.subTest(change=change),
                self.assertRaisesRegex(
                    CorpusError,
                    "^invalid_product_2$"
                    if change.get("id") == "a50"
                    else "^invalid_product_1$",
                ),
            ):
                Catalog(self.data | {"products": [row | change, *self.data["products"][1:]]})

    def test_cis_preserves_source(self):
        row = "\t".join(["00000001", "Démo inventée", "comprimé", *([""] * 9)])
        self.path.write_bytes((row + "\r\n").encode("cp1252"))
        stamp = date(2026, 1, 1)
        lines = list(read_cis(self.path, updated=stamp))
        self.assertEqual(len(lines), 1)
        self.assertEqual(
            (lines[0].cis, lines[0].name, lines[0].updated),
            ("00000001", "Démo inventée", stamp),
        )
        with self.assertRaises(CorpusError):
            list(read_cis(self.path, updated=stamp, encoding="utf-8-sig"))
        with self.assertRaises(ValueError):
            list(read_cis(self.path, updated=None))
        for invalid in ("", "only two\tcolumns", row + "\n" + row, "x" * 17000):
            self.path.write_bytes(invalid.encode("cp1252"))
            with self.assertRaises(CorpusError):
                list(read_cis(self.path, updated=stamp))

    def call(self, *args, stdin=b""):
        return subprocess.run(
            [sys.executable, "-m", "pharmasearch", *args],
            input=stdin,
            capture_output=True,
            timeout=60,
            check=False,
        )

    def test_cli(self):
        result = self.call(DEMO, "--check")
        self.assertEqual(json.loads(result.stdout), {"products": 8})
        batch = self.call(
            DEMO,
            "--exact",
            "--limit",
            "1",
            stdin="Zéfalyne 25 mg cp\nZefalyne\nLunexyl\n".encode(),
        )
        self.assertEqual(batch.returncode, 0)
        records = [json.loads(line) for line in batch.stdout.splitlines()]
        self.assertEqual([r["status"] for r in records], ["match", "ambiguous", "unknown"])
        self.assertIsNone(records[1]["selected_id"])
        self.assertEqual(records[1]["total"], 4)
        self.assertNotIn(b"Lunexyl", batch.stdout)

    def test_cli_rejects_private_input_silently(self):
        for path, stdin in (
            (self.path, b""),
            (DEMO, b"sentinel\xff"),
            (DEMO, b"sentinel" * 200),
        ):
            result = self.call(path, stdin=stdin)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)
            self.assertNotIn(b"sentinel", result.stderr)
            self.assertNotIn(str(self.path).encode(), result.stderr)

    def test_examples(self):
        for file in sorted((ROOT / "examples").glob("*.py")):
            output = subprocess.run(
                [sys.executable, str(file)], check=True, timeout=60, capture_output=True
            )
            self.assertIn(b"ambiguous", output.stdout)
