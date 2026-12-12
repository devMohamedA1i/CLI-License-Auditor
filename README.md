# cli-license-auditor

Scan Python requirements and npm manifests/lockfiles to flag non-permissive or unknown open-source licences.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Dependency licences are legal constraints, not metadata trivia. This auditor makes permissive-policy violations visible in CI for direct dependencies.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Audit project files:

```bash
cli-license-auditor requirements.txt package.json --strict
```

3. Audit installed distributions as JSON:

```bash
cli-license-auditor --installed --format json > licences.json
```

## Architecture

Requirements and npm manifests are parsed into package records classified against a permissive SPDX-prefix policy (MIT, Apache-2.0, BSD, ISC, Unlicense, CC0). Copyleft markers and unknown licences are flagged. Installed mode reads distribution metadata.

## Usage

```python
from cli_license_auditor import audit_paths

report = audit_paths(["requirements.txt", "package.json"])
print([p.name for p in report.flagged])
```

CLI flags: positional `paths`, `--installed`, `--format {text,json}`, and `--strict`.

## License

Apache-2.0. See [LICENSE](LICENSE).
