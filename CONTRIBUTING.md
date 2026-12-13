# Contributing

Issues and pull requests in English or French are welcome. For sensitive findings use [private reporting](SECURITY.md).

## Make a useful change

1. Start with one invented input, the expected status, the current result and the smallest fictional catalogue that reproduces it. Include the OS and Python version.
2. Explain how your proposed rule handles conflicts, missing information and ambiguity. A plausible spelling must never override contradictory evidence.
3. Add a regression test. For vocabulary additions include a positive example, a near miss and a case requiring abstention. Document any new parsing limit.
4. Work on a branch. Keep your change focused. Run the checks below before requesting review.

```sh
python -m venv .venv
```

Activate with `.venv\Scripts\Activate.ps1` in PowerShell or `. .venv/bin/activate` in a POSIX shell.

```sh
python -m pip install -e .
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m unittest discover -s tests -v
python -m benchmarks.run
```

Do not submit patient information, real queries, credentials, inventory or private datasets. For a new source, provide its official licence link, attribution rules, update cadence and a synthetic fixture. Keep the reader separate from clinical interpretation. Contributions must be yours to share and are submitted under the [project licence](LICENSE). Disclose adapted material and preserve required notices.

Maintainers check the source of each change, reproduce the example, review safety and data boundaries, and record the reason for acceptance or rejection. Maintainers must review generated contributions and releases. See the [code of conduct](CODE_OF_CONDUCT.md).
