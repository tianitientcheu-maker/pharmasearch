# PharmaSearch 0.1.0

An early Python toolkit for finding a medication label in your own catalogue. Try the included invented data, inspect an exclusion and report any unsafe selection with a synthetic reproducer.

## Highlights

- Local API and JSON-lines CLI. Python 3.11 or later, no runtime dependencies.
- Brand and ingredient search with explicit dose, concentration, composition and form checks.
- Bounded spelling suggestions and multilingual request frames that require review.
- Source-preserving French CIS staging, examples, and two synthetic evaluation suites.

## Install and verify

Check the SHA-256 digest for your file in `SHA256SUMS.txt`. To install the wheel offline, run the following from the download directory.

```sh
python -m pip install --no-index --no-deps ./pharmasearch-0.1.0-py3-none-any.whl
python -c "from importlib.metadata import version; print(version('pharmasearch'))"
```

The source archive includes examples, tests and documentation. Its build requires the backend specified in `pyproject.toml`. From the extracted source directory, run `python examples/lookup.py` and `python -m unittest discover -s tests -v`.

## Limits

The public interface is new. Only limited Latin-script label formats and sentence patterns are supported. The corpus owner must curate aliases and verify source rights, units and forms. Synthetic regression tests do not show clinical performance. A result is never proof of therapeutic equivalence, substitution, dosing or availability. Use no personal or proprietary data in issue reports.
