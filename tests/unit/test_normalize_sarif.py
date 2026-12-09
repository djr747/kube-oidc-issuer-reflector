"""Regression tests for the SARIF normalizer's workspace path containment.

The normalizer is a CI helper invoked with report paths. These tests lock in the
security fix: a report path that escapes the workspace (parent traversal or an
absolute path) must be refused instead of read or overwritten.
"""

import importlib.util
import json
from pathlib import Path

import pytest

# scripts/ holds CI helper scripts and is not an installed package (the editable
# install maps only `app`), so load the normalizer directly from the repo tree.
_MODULE_PATH = Path(__file__).resolve().parents[2] / "scripts" / "normalize_sarif.py"
_SPEC = importlib.util.spec_from_file_location("normalize_sarif", _MODULE_PATH)
assert _SPEC is not None, f"cannot load SARIF normalizer from {_MODULE_PATH}"
assert _SPEC.loader is not None, f"cannot load SARIF normalizer from {_MODULE_PATH}"
_normalizer = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_normalizer)

normalize_file = _normalizer.normalize_file
normalize_sarif = _normalizer.normalize_sarif


def test_normalize_sarif_keeps_valid_and_drops_invalid_severity():
    """Only valid 0-10 severity scores survive normalization."""
    result = normalize_sarif(
        {
            "runs": [
                {
                    "results": [
                        {"rule": {"security-severity": "9.8"}},
                        {"rule": {"security-severity": "bogus"}},
                        {"rule": {"security-severity": 11}},
                    ]
                }
            ]
        }
    )
    rules = result["runs"][0]["results"]
    assert rules[0]["rule"]["security-severity"] == "9.8"
    assert "security-severity" not in rules[1]["rule"]
    assert "security-severity" not in rules[2]["rule"]


def test_normalize_file_rewrites_valid_report_in_place(tmp_path, monkeypatch):
    """A report inside the workspace is normalized in place."""
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "report.sarif"
    target.write_text(json.dumps({"runs": [{"results": [{"rule": {"security-severity": "7.5"}}]}]}))

    assert normalize_file(target) is True
    data = json.loads(target.read_text())
    assert data["runs"][0]["results"][0]["rule"]["security-severity"] == "7.5"


def test_normalize_file_absent_report_is_false(tmp_path, monkeypatch):
    """An absent in-workspace report is a no-op, not an error."""
    monkeypatch.chdir(tmp_path)
    assert normalize_file(tmp_path / "missing.sarif") is False


def test_normalize_file_refuses_parent_traversal(tmp_path, monkeypatch):
    """A ``..`` escape is refused instead of read or overwritten."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError):
        normalize_file(Path("../outside.sarif"))


def test_normalize_file_refuses_absolute_outside_workspace(tmp_path, monkeypatch):
    """An absolute path outside the workspace is refused."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError):
        normalize_file(Path("/etc/hosts"))
