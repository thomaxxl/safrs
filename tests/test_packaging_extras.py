from __future__ import annotations

import tomllib
from pathlib import Path

from packaging.requirements import Requirement


def test_pyproject_exposes_fastapi_and_flask_extras() -> None:
    pyproject_path = Path("pyproject.toml")
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    base_deps = set(pyproject["project"]["dependencies"])
    extras = pyproject["project"]["optional-dependencies"]

    assert "fastapi" in extras
    assert "flask" in extras
    fastapi, = (Requirement(dep) for dep in extras["fastapi"] if Requirement(dep).name == "fastapi")
    assert fastapi.extras == {"standard"}
    assert ">=0.135.1" in {str(spec) for spec in fastapi.specifier}
    for version in ("0.135.1", "0.136.3", "0.168.4"):
        assert version in fastapi.specifier
    assert fastapi in {Requirement(dep) for dep in base_deps}
    for group in ("all", "dev", "test"):
        assert fastapi in {Requirement(dep) for dep in extras[group]}
    assert "flask-restful-swagger-2>=0.35" in extras["flask"]
    assert "flask-restful-swagger-2>=0.35" in base_deps


def test_setup_py_defines_matching_adapter_extras() -> None:
    setup_py = Path("setup.py").read_text(encoding="utf-8")
    assert '"flask": flask_extra' in setup_py
    assert '"fastapi": fastapi_extra' in setup_py
    assert '"all": flask_extra + fastapi_extra' in setup_py
