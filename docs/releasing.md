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

Generate SHA-256 sums for the exact tested files. Require review of the commit, checks, notes and digests. Tag the reviewed commit and publish only approved assets. Retain tested files as immutable evidence. A published version must never be overwritten. For a serious defect, publish a warning, consider yanking the affected package and ship a separately verified patch.

## Publish reviewed files to PyPI

1. Push the reviewed revision to `main` and wait for **Checks** to pass on that commit. The project owner tags the commit `vX.Y.Z` using the version in `pyproject.toml` and publishes a GitHub release with exactly three assets. Upload `pharmasearch-X.Y.Z-py3-none-any.whl`, `pharmasearch-X.Y.Z.tar.gz` and `SHA256SUMS.txt`. Use lowercase SHA-256 digests, two spaces and the bare filename on each of the two lines in the manifest.
2. Open [Actions → Publish to PyPI](https://github.com/tianitientcheu-maker/pharmasearch/actions/workflows/publish.yml) and select **Run workflow** on `main`. Enter the release tag. Leave the publish box unchecked for a read-only check. Inspect the reported commit and hashes.
3. Run it with the same tag and the publish box checked to publish. Only the repository owner can start or repeat this operation. The `pypi` environment accepts deployments from `main` only. The upload job uses GitHub OIDC and the official PyPA action with attestations. It downloads the reviewed files again, checks their hashes and uploads them unchanged. It never builds or checks out project code.
4. Check the two SHA-256 digests and the fresh installation from the public PyPI index in the `verify` job. After a partial upload, rerun for the same tag. Matching files are skipped. A conflicting or withdrawn file stops publication. Investigate failures before retrying. The first release also requires the original commit and the pinned manifest digest.

The [PyPI Trusted Publisher](https://docs.pypi.org/trusted-publishers/) must match the GitHub owner `tianitientcheu-maker`, repository `pharmasearch`, workflow filename `publish.yml` and environment `pypi`. Protect changes to the workflow and default branch. Recheck the configuration after any ownership transfer. No PyPI API token is required.
