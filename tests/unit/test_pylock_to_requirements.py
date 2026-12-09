"""Regression tests for the pylock requirements exporter.

The exporter is a CI helper invoked with lock and output paths. These tests
lock in two behaviors: the conversion renders every locked package as an exact
pin with its environment marker, and a path that escapes the workspace (parent
traversal or an absolute path) is refused instead of read or overwritten.
"""

import importlib.util
from pathlib import Path

import pytest

# scripts/ holds CI helper scripts and is not an installed package (the editable
# install maps only `app`), so load the exporter directly from the repo tree.
_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
_MODULE_PATH = _SCRIPTS / "pylock_to_requirements.py"
_SPEC = importlib.util.spec_from_file_location("pylock_to_requirements", _MODULE_PATH)
assert _SPEC is not None, f"cannot load pylock exporter from {_MODULE_PATH}"
assert _SPEC.loader is not None, f"cannot load pylock exporter from {_MODULE_PATH}"
_exporter = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_exporter)

export_file = _exporter.export_file
requirements_from_lock = _exporter.requirements_from_lock

_LOCK_TOML = 'lock-version = "1.0"\n\n[[packages]]\nname = "flask"\nversion = "3.1.3"\n'


def test_requirements_from_lock_renders_exact_pins_sorted():
    """Every locked package becomes an exact pin, sorted case-insensitively."""
    rendered = requirements_from_lock(
        {
            "packages": [
                {"name": "Flask", "version": "3.1.3"},
                {"name": "aiohttp", "version": "3.14.5"},
            ]
        }
    )
    assert rendered == "aiohttp==3.14.5\nFlask==3.1.3\n"


def test_requirements_from_lock_preserves_markers():
    """Environment markers survive so Snyk resolves the same tree as the lock."""
    rendered = requirements_from_lock(
        {
            "packages": [
                {"name": "colorama", "version": "0.4.6", "marker": "sys_platform == 'win32'"}
            ]
        }
    )
    assert rendered == "colorama==0.4.6 ; sys_platform == 'win32'\n"


def test_requirements_from_lock_rejects_malformed_entries():
    """Malformed lock data fails loudly instead of emitting a bad pin."""
    with pytest.raises(ValueError, match="packages array"):
        requirements_from_lock({})
    with pytest.raises(ValueError, match="entries must be tables"):
        requirements_from_lock({"packages": ["not-a-table"]})
    with pytest.raises(ValueError, match="valid distribution names"):
        requirements_from_lock({"packages": [{"name": "../evil", "version": "1.0"}]})
    with pytest.raises(ValueError, match="invalid locked version"):
        requirements_from_lock({"packages": [{"name": "ok", "version": "1.0.*"}]})
    with pytest.raises(ValueError, match="invalid environment marker"):
        requirements_from_lock({"packages": [{"name": "ok", "version": "1.0", "marker": "a\nb"}]})


def test_export_file_writes_pins_inside_workspace(tmp_path, monkeypatch):
    """A lock inside the workspace exports exact pins to the output path."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pylock.toml").write_text(_LOCK_TOML, encoding="utf-8")

    export_file(Path("pylock.toml"), Path("snyk-requirements.txt"))

    assert (tmp_path / "snyk-requirements.txt").read_text(encoding="utf-8") == "flask==3.1.3\n"


def test_export_file_refuses_lock_outside_workspace(tmp_path, monkeypatch):
    """A ``..`` escape in the lock path is refused instead of read."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="outside the workspace"):
        export_file(Path("../pylock.toml"), Path("snyk-requirements.txt"))


def test_export_file_refuses_output_outside_workspace(tmp_path, monkeypatch):
    """An absolute output path outside the workspace is refused."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pylock.toml").write_text(_LOCK_TOML, encoding="utf-8")
    with pytest.raises(ValueError, match="outside the workspace"):
        export_file(Path("pylock.toml"), Path("/etc/hosts"))
