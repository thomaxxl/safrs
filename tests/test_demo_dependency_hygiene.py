from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from packaging.version import Version


REPO_ROOT = Path(__file__).resolve().parents[1]
DEMO_ROOT = REPO_ROOT / "examples" / "docker_fastapi_demo"
FRONTEND_ROOT = DEMO_ROOT / "frontend"
VENDOR_ROOT = DEMO_ROOT / "vendor" / "safrs-jsonapi-client"


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _locked_versions(lock: dict[str, Any], package_name: str) -> set[Version]:
    suffix = f"node_modules/{package_name}"
    return {
        Version(details["version"])
        for path, details in lock["packages"].items()
        if path == suffix or path.endswith(f"/{suffix}")
    }


def test_frontend_lock_matches_manifest_and_uses_https_git_sources() -> None:
    manifest = _read_json(FRONTEND_ROOT / "package.json")
    lock = _read_json(FRONTEND_ROOT / "package-lock.json")
    lock_root = lock["packages"][""]

    assert lock_root["dependencies"] == manifest["dependencies"]
    assert lock_root["devDependencies"] == manifest["devDependencies"]

    git_sources = [
        details["resolved"]
        for details in lock["packages"].values()
        if str(details.get("resolved", "")).startswith("git+")
    ]
    assert git_sources
    assert all(source.startswith("git+https://") for source in git_sources)


def test_frontend_lock_keeps_security_fixed_dependency_floors() -> None:
    lock = _read_json(FRONTEND_ROOT / "package-lock.json")
    minimum_versions = {
        "@vitejs/plugin-react": Version("6.0.2"),
        "dompurify": Version("3.5.2"),
        "lodash": Version("4.18.1"),
        "picomatch": Version("4.0.4"),
        "nanoid": Version("3.3.20"),
        "source-map-js": Version("1.3.0"),
        "postcss": Version("8.5.35"),
        "react-admin": Version("5.14.6"),
        "react-router": Version("7.18.8"),
        "react-router-dom": Version("7.18.8"),
        "vite": Version("8.4.5"),
        "yaml": Version("2.8.3"),
    }

    for package_name, minimum_version in minimum_versions.items():
        versions = _locked_versions(lock, package_name)
        assert versions, f"{package_name} is missing from the frontend lock"
        assert min(versions) >= minimum_version

    assert _locked_versions(lock, "@babel/core") == set()
    assert _locked_versions(lock, "esbuild") == set()
    assert _locked_versions(lock, "decode-uri-component") == set()


def test_vendored_client_lock_contains_only_runtime_dependencies() -> None:
    manifest = _read_json(VENDOR_ROOT / "package.json")
    lock = _read_json(VENDOR_ROOT / "package-lock.json")
    lock_root = lock["packages"][""]

    assert lock_root["dependencies"] == manifest["dependencies"]
    assert "devDependencies" not in lock_root
    assert all(not details.get("dev", False) for details in lock["packages"].values())
    assert min(_locked_versions(lock, "yaml")) >= Version("2.8.3")


def test_demo_container_installs_the_audited_frontend_lock() -> None:
    dockerfile = (DEMO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    entrypoint = (DEMO_ROOT / "entrypoint.sh").read_text(encoding="utf-8")

    assert "npm ci --no-audit --no-fund" in dockerfile
    assert "npm ci --no-audit --no-fund" in entrypoint
    assert "--package-lock=false" not in dockerfile
    assert "--package-lock=false" not in entrypoint


def test_demo_installs_the_root_package_with_fastapi() -> None:
    import yaml

    compose = yaml.safe_load((DEMO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    build = compose["services"]["northwind-demo"]["build"]
    assert (DEMO_ROOT / build["context"]).resolve() == REPO_ROOT
    dockerfile = REPO_ROOT / build["dockerfile"]
    assert dockerfile == DEMO_ROOT / "Dockerfile"
    image = dockerfile.read_text(encoding="utf-8")
    assert "/opt/safrs[fastapi]" in image
    assert "COPY safrs /opt/safrs/safrs" in image
    assert not (DEMO_ROOT / "vendor/safrs/pyproject.toml").exists()
    assert not (VENDOR_ROOT / "old_refs/simple-spa").is_symlink()
    assert "vendor/safrs" not in (DEMO_ROOT / "backend/requirements.txt").read_text(encoding="utf-8")
    assert "COPY . " not in image
    ignore = (DEMO_ROOT / "Dockerfile.dockerignore").read_text(encoding="utf-8").splitlines()
    assert [line for line in ignore if line and not line.startswith("#")][0] == "**"
    assert "**/.env*" in ignore
    assert "**/node_modules/" in ignore
