"""Run against invented labels from any working directory."""

from pathlib import Path

from pharmasearch import Catalog

catalog = Catalog.load(Path(__file__).with_name("catalog.json"))
for text in (
    "Zefalyne 25 mg cp",
    "Zefalyne",
    "Where can I find Zéfalyne 50 mg tablets?",
    "Zefalyne 50 mg suppositoire",
    "sovalune 5 mg + noravelle 25 mg gélule",
    "Lunexyl 10 mg/ml oral suspension",
    "Sansnom",
):
    result = catalog.search(text)
    print(result.status, result.selected_id or "-", result.reason, result.total)
    for item in result.candidates:
        label = catalog.get(item.id)
        print(" ", label.id, label.form, item.evidence, item.review)
