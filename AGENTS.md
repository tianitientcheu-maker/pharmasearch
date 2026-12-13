# Working on PharmaSearch

Read the README, docs/architecture.md and the affected tests. Preserve other contributors' changes. Use synthetic data only. Do not access private catalogues or remote services to implement a search.

Keep the runtime standard-library-only and safe to import offline. Never add telemetry or raw query logging. An incompatible strength, composition or form must override lexical similarity. Fuzzy and incomplete results require review. Never imply availability, dosing guidance or therapeutic equivalence.

Use a virtual environment, install with `python -m pip install -e .` and install `requirements-dev.txt` for development tools. Run `python -m unittest discover -s tests -v`, `python -m benchmarks.run`, Ruff and relevant release checks. Add regression tests and update both READMEs for public behaviour changes. Keep a single version in `pyproject.toml`.

Report what was actually executed and where. Never create a public release, upload a package, change repository visibility or contact third parties without explicit maintainer approval.
