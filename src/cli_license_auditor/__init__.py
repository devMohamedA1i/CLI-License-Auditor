"""Dependency licence auditor."""

from .core import (
    AuditReport,
    PackageInfo,
    audit_paths,
    installed_packages,
    parse_package_json,
    parse_requirements,
)

__version__ = "0.1.0"
__all__ = [
    "AuditReport",
    "PackageInfo",
    "audit_paths",
    "installed_packages",
    "parse_package_json",
    "parse_requirements",
]
