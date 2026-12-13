# Security and safety

The initial 0.1 series is experimental. Security fixes target the latest published 0.1 patch. No maintenance SLA or clinical certification is implied.

## Report privately

Use **Security → Report a vulnerability** on the project's GitHub repository. If private reporting is unavailable, open a public issue containing only a request for a private channel. Never include exploit details, sensitive labels, customer names, screenshots of real systems, prescriptions or credentials in public reports.

Describe the affected version, OS, expected behaviour and a minimal reproduction using invented data. Maintainers should reproduce privately, assess affected versions, prepare a regression test and fix, and coordinate disclosure before publishing an advisory. Treat a silent incompatible selection as a safety concern.

## Operate locally

- Load only trusted, permissioned files from controlled local paths. Do not pass untrusted paths or network shares to loaders.
- The library has no network client, telemetry or persistent query log. Results contain catalogue IDs and a version. Callers control logging, backups, permissions and isolation between sources.
- Limit input rates and process resources in a host service. A bounded output does not bound all matching work. The CLI processes standard input one line at a time.
- The package does not verify the source's truth, currency or authorization. Require human review. Keep unsupported details visible outside the index and abstain when they matter.
- Verify artefacts and dependency changes before upgrades. See [release checks](docs/releasing.md).
