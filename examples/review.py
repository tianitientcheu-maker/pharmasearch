"""Count unresolved searches without printing input names or creating a log."""

from collections import Counter
from pathlib import Path

from pharmasearch import Catalog

catalog = Catalog.load(Path(__file__).with_name("catalog.json"))
labels = [
    "Zefalyne 50mg cp",
    "Lunexil 10mg/ml suspension buvable",
    "Zefalyne",
    "Zefalyne 99mg cp",
]
counts = Counter(catalog.search(text, fuzzy=False).status for text in labels)
print(dict(sorted(counts.items())))
