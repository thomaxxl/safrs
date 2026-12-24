from __future__ import annotations

import runpy
import sys
from pathlib import Path
from unittest.mock import Mock, patch

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
BASE = {Requirement(dep) for dep in PROJECT["dependencies"]}
EXTRAS = {
    group: {Requirement(dep) for dep in deps}
    for group, deps in PROJECT["optional-dependencies"].items()
}


def test_fastapi_is_optional_and_flask_is_included() -> None:
    assert "fastapi" not in {dep.name.lower() for dep in BASE}
    assert Requirement("Flask>=3.1.3") in BASE
    assert Requirement("flask-restful-swagger-2>=0.35") in EXTRAS["flask"]
    assert EXTRAS["flask"] <= BASE
    (fastapi,) = (dep for dep in EXTRAS["fastapi"] if dep.name.lower() == "fastapi")
    assert fastapi.extras == {"standard"}
    assert ">=0.135.1" in {str(spec) for spec in fastapi.specifier}
    for version in ("0.135.1", "0.136.3", "0.168.4"):
        assert version in fastapi.specifier
    for group in ("all", "dev", "test"):
        assert fastapi in EXTRAS[group]


def test_legacy_setup_matches_package_dependencies(monkeypatch) -> None:
    # Inspect the legacy setup() arguments without running a build or installing anything.
    monkeypatch.chdir(ROOT)
    setuptools = Mock()
    with patch.dict(sys.modules, {"setuptools": setuptools}):
        runpy.run_path("setup.py")
    setuptools.setup.assert_called_once()
    legacy = setuptools.setup.call_args.kwargs
    assert {Requirement(dep) for dep in legacy["install_requires"]} == BASE
    for group, deps in EXTRAS.items():
        assert {Requirement(dep) for dep in legacy["extras_require"][group]} == deps
