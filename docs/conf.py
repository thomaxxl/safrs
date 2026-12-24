"""Use the version literal without initializing an application or database."""

from pathlib import Path
from runpy import run_path

project = "SAFRS"
author = "Thomas Pollet"
root = Path(__file__).resolve().parents[1]
release = run_path(str(root / "safrs" / "__about__.py"))["__version__"]
version = ".".join(release.split(".")[:2])
exclude_patterns = ["_build"]
