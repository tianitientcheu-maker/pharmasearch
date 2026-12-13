# PharmaSearch by MedInStock

[Français](README.fr.md) · [API](docs/api.md) · [Catalogue format](docs/catalogues.md) · [Evaluation](docs/evaluation.md)

Find medication **labels** in a catalogue you control. PharmaSearch reads French, English and selected Spanish expressions, compares explicit strengths and forms, and explains which records need review. It runs on Python 3.11+ using only the standard library. There is no account, service, model download or bundled medicine database.

**0.1.0 is an early developer release.** A match only links text to a row in the supplied catalogue. It says nothing about therapeutic equivalence, appropriate dosing, substitution, dispensing, stock or market availability. A qualified human must verify the actual product and its source. Do not use this tool to make patient-care decisions.

## Try it locally

From the repository root, use a fresh Python environment. The examples use invented names and amounts. Supply the wheel path in place of the dot for an offline installation.

```sh
python -m pip install .
python examples/lookup.py
python -m pharmasearch examples/catalog.json --check
```

```python
from pharmasearch import Catalog

catalog = Catalog.load("examples/catalog.json")
hit = catalog.search("Zéfalyne 0,025 g cp")
print(hit.status, hit.selected_id)  # match a25
print(hit.candidates[0].evidence)  # ('brand', 'form', 'strength')
print(catalog.search("Zefalyne").status)  # ambiguous
print(catalog.search("Zefalyne 75 mg cp").status)  # incompatible
```

### Why didn't a name match?

| Synthetic query | Decision | Explanation |
| --- | --- | --- |
| `noravella 25 mg comprimido` | `match` | A declared ingredient alias, tablet form and strength identify one row. |
| `Qui peut me dépanner avec Zefalyne 25 mg cp ?` | `review` | A recognised sentence supplies a candidate for verification. |
| `Lunexyl 10 mg/ml oral suspension` | `review` | One spelling edit. The concentration agrees with 50 mg per 5 mL. |
| `noravelle 5 mg + sovalune 25 mg capsule` | `incompatible` | The amounts are attached to the wrong ingredients. |
| `Zefalyne 1,000 mg cp` | `invalid` | The separator can change the amount. |
| `zzqx` | `unknown` | No suitable name in this catalogue. |

Only `match` sets `selected_id`. Even an exact identifier match just locates a record. The ranking score is a sorting aid, never a probability. Fuzzy search can be turned off with `fuzzy=False` or `--exact`. Query responses omit the original text. Treat record IDs and returned labels as sensitive in your own system.

## Bring a catalogue

Create a UTF-8 JSON file following [the schema and validation rules](docs/catalogues.md). Keep source versions and market-specific aliases separate. The [BDPM reader](src/pharmasearch/bdpm.py) can stage original French CIS labels for manual curation. It never infers validated ingredients from free text.

Run `python -m pharmasearch examples/catalog.json`, then enter one label per line on standard input. Each response is one JSON object. End the stream with EOF. See [the batch example](examples/review.py) for local aggregate counts.

## Install from a release

Verify the release SHA-256 sums against a trusted copy. With the wheel in the current directory, installation requires no network access.

```sh
python -m pip install --no-index --no-deps ./pharmasearch-0.1.0-py3-none-any.whl
```

Building from source requires the build backend in `pyproject.toml`. See [build and release checks](docs/releasing.md).

## Reproduce and contribute

```sh
python -m unittest discover -s tests -v
python -m benchmarks.run --size 1000 --runs 30
```

The 36 decision cases and the 32 × 12 matrix test specific synthetic scenarios. They cannot estimate accuracy on a national catalogue. The [architecture](docs/architecture.md) explains the boundaries and the [comparison](docs/ecosystem.md) places them alongside existing tools.

This independent project grew out of medication search work in MedInStock. It has its own code history and public API. Contributions are welcome in English or French, especially counterexamples built with **invented** labels. Read [CONTRIBUTING](CONTRIBUTING.md), [SECURITY](SECURITY.md) and [the roadmap](ROADMAP.md).

Licensed under [Apache-2.0](LICENSE). See [NOTICE](NOTICE). Source data retains its own terms.
