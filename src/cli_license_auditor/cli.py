"""CLI for cli-license-auditor."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import audit_paths, installed_packages


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-license-auditor",
        description="Flag non-permissive or unknown dependency licences.",
    )
    p.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="requirements.txt, package.json, lockfiles, or project directories",
    )
    p.add_argument("--installed", action="store_true", help="audit installed Python distributions")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--strict", action="store_true", help="exit 1 when any package is flagged")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.installed:
            from .core import AuditReport

            report = AuditReport(tuple(installed_packages()))
        else:
            if not args.paths:
                raise ValueError("provide at least one path or use --installed")
            report = audit_paths(args.paths)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            for package in report.packages:
                mark = "ok" if package.permissive else "FLAG"
                print(f"{mark} {package.name} {package.version} {package.license}")
            print(f"flagged: {len(report.flagged)} / {len(report.packages)}")
        return 1 if args.strict and not report.ok else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
