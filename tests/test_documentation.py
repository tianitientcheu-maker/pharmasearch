"""Execute the published Python examples from the source distribution."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from pharmasearch import Catalog

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def test_readme_and_api(self):
        for doc in ("README.md", "README.fr.md", "docs/api.md", "docs/catalogues.md"):
            with self.subTest(doc=doc):
                source = (ROOT / doc).read_text(encoding="utf-8")
                chunks = re.findall(r"```python\n(.*?)```", source, re.S)
                self.assertTrue(chunks)
                for code in chunks:
                    done = subprocess.run(
                        [sys.executable, "-c", code],
                        cwd=ROOT,
                        capture_output=True,
                        check=True,
                        timeout=60,
                    )
                    if doc.startswith("README"):
                        self.assertIn(b"match a25", done.stdout)
                        self.assertIn(b"incompatible", done.stdout)
                        self.assertIn(b"ambiguous", done.stdout)

    def test_example_json(self):
        text = (ROOT / "docs/catalogues.md").read_text(encoding="utf-8")
        source = re.search(r"```json\n(.*?)```", text, re.S)[1]
        self.assertEqual(
            Catalog(json.loads(source)).search("noravella 25 mg cp").selected_id, "a25"
        )
