"""Audit Python and npm dependency licences against a permissive policy."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

PERMISSIVE_PREFIXES = ("MIT", "Apache-2.0", "BSD-", "ISC", "Unlicense", "0BSD", "CC0")
COPYLEFT_MARKERS = ("GPL", "AGPL", "LGPL", "MPL-", "EPL-", "EUPL")
KNOWN_LICENSES = {
    "requests": "MIT",
    "httpx": "BSD-3-Clause",
    "fastapi": "MIT",
    "pydantic": "MIT",
    "uvicorn": "BSD-3-Clause",
    "pytest": "MIT",
    "ruff": "MIT",
    "react": "MIT",
    "react-dom": "MIT",
    "express": "MIT",
    "lodash": "MIT",
    "typescript": "Apache-2.0",
    "vitest": "MIT",
    "zod": "MIT",
}


@dataclass(frozen=True, slots=True)
class PackageInfo:
    name: str
    version: str = ""
    license: str = "UNKNOWN"
    source: str = ""

    @property
    def permissive(self):
        value = self.license
        return any(value.startswith(prefix) for prefix in PERMISSIVE_PREFIXES)

    @property
    def copyleft(self):
        return any(marker in self.license for marker in COPYLEFT_MARKERS)

    def to_dict(self):
        return {
            "name": self.name,
            "version": self.version,
            "license": self.license,
            "source": self.source,
            "permissive": self.permissive,
            "copyleft": self.copyleft,
        }


@dataclass(frozen=True, slots=True)
class AuditReport:
    packages: tuple[PackageInfo, ...]

    @property
    def ok(self):
        return all(p.permissive for p in self.packages)

    @property
    def flagged(self):
        return [p for p in self.packages if not p.permissive]

    def to_dict(self):
        return {
            "ok": self.ok,
            "total": len(self.packages),
            "flagged": [p.to_dict() for p in self.flagged],
            "packages": [p.to_dict() for p in self.packages],
        }


def classify(license_name):
    value = str(license_name or "UNKNOWN")
    return value


def parse_requirements(path):
    packages = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        name = re.split(r"[<>=!~\[]", line, maxsplit=1)[0].strip().lower()
        if name:
            packages.append(
                PackageInfo(name, "", KNOWN_LICENSES.get(name, "UNKNOWN"), "requirements")
            )
    return packages


def parse_package_json(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    packages = []
    for section in ("dependencies", "devDependencies"):
        for name, version in (data.get(section) or {}).items():
            packages.append(
                PackageInfo(
                    name, str(version), KNOWN_LICENSES.get(name.lower(), "UNKNOWN"), "package.json"
                )
            )
    return packages


def parse_package_lock(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    packages = {}
    for entry in (data.get("packages") or {}).values():
        if not isinstance(entry, dict):
            continue
        name = entry.get("name") or ""
        version = str(entry.get("version", ""))
        if name:
            packages[name] = PackageInfo(
                name, version, KNOWN_LICENSES.get(name.lower(), "UNKNOWN"), "package-lock"
            )
    return list(packages.values())


def installed_packages():
    from importlib import metadata

    packages = []
    for dist in metadata.distributions():
        name = dist.metadata.get("Name", "")
        license_name = dist.metadata.get("License") or "UNKNOWN"
        packages.append(PackageInfo(name, dist.version, classify(license_name), "installed"))
    return packages


def audit_paths(paths):
    packages = []
    for raw in paths or []:
        path = Path(raw)
        if path.is_dir():
            for candidate in ("requirements.txt", "package.json", "package-lock.json"):
                child = path / candidate
                if child.exists():
                    packages.extend(audit_paths([child]))
            continue
        name = path.name
        if name == "requirements.txt":
            packages.extend(parse_requirements(path))
        elif name == "package-lock.json":
            packages.extend(parse_package_lock(path))
        elif name == "package.json":
            packages.extend(parse_package_json(path))
        else:
            raise ValueError(f"unsupported audit input: {path}")
    seen = {}
    for package in packages:
        seen.setdefault(package.name.lower(), package)
    return AuditReport(tuple(sorted(seen.values(), key=lambda p: p.name.lower())))
