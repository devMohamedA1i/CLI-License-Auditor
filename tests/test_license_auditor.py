import json

from cli_license_auditor import audit_paths, parse_package_json, parse_requirements
from cli_license_auditor.cli import main


def test_requirements_classification(tmp_path):
    path = tmp_path / "requirements.txt"
    path.write_text("requests>=2.0\nunknown-lib==1.0\n")
    packages = parse_requirements(path)
    assert packages[0].permissive is True
    assert packages[1].license == "UNKNOWN"


def test_package_json(tmp_path):
    path = tmp_path / "package.json"
    path.write_text(
        json.dumps({"dependencies": {"react": "^18"}, "devDependencies": {"typescript": "^5"}})
    )
    packages = parse_package_json(path)
    assert {p.name for p in packages} == {"react", "typescript"}
    assert all(p.permissive for p in packages)


def test_audit_flags_unknown(tmp_path):
    req = tmp_path / "requirements.txt"
    req.write_text("requests\nmystery-pkg\n")
    pkg = tmp_path / "package.json"
    pkg.write_text(json.dumps({"dependencies": {"react": "18"}}))
    report = audit_paths([req, pkg])
    assert not report.ok
    assert [p.name for p in report.flagged] == ["mystery-pkg"]


def test_cli_strict(tmp_path, capsys):
    req = tmp_path / "requirements.txt"
    req.write_text("unknown-pkg==1\n")
    assert main([str(req), "--format", "json", "--strict"]) == 1
    assert '"ok": false' in capsys.readouterr().out
