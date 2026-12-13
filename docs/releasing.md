# Releasing a reviewed revision

Use a clean checkout of an approved commit and a fresh development environment. Inspect history, licence notices and the complete file list. Never build from a working directory that also contains a private catalogue. Build tools require a package index or an approved local wheelhouse.

```sh
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m bandit -q -r src
python -m pip_audit -r requirements-dev.txt
python -m build
python -m twine check --strict dist/*
```

On shells that do not expand wildcards, pass the two filenames explicitly. Verify `METADATA` and `PKG-INFO`, including the absence of runtime requirements. Inspect both archive member lists. Run [Gitleaks](https://github.com/gitleaks/gitleaks) against all Git revisions, the working tree and expanded distributions. Review all findings before tagging.

```sh
gitleaks git --log-opts="--all" --redact .
gitleaks dir --redact --max-archive-depth=3 dist
```

Install each distribution separately into a fresh virtual environment. For each installed version run the following from the source root without `PYTHONPATH` or an editable installation.

```sh
python -m unittest discover -s tests -v
python examples/lookup.py
python examples/review.py
python -m benchmarks.run --size 1000 --runs 30
```

For 0.1.0 the explicit installation commands, each in **its own** environment, are given below. The source installation resolves the pinned backend.

```sh
python -m pip install --no-index --no-deps dist/pharmasearch-0.1.0-py3-none-any.whl
python -m pip install --no-deps dist/pharmasearch-0.1.0.tar.gz
```

Generate SHA-256 sums for the exact tested files. Require review of the commit, checks, notes and digests. Tag the reviewed commit and publish only approved assets. No workflow uploads releases. Retain tested files as immutable evidence. A published version must never be overwritten. For a serious defect, publish a warning, consider yanking the affected package and ship a separately verified patch.
