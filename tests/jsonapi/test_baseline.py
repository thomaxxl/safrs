"""Regression snapshot. Use audit.py --strict for actual conformance."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SHARED = set("""
accept-charset accept-ext post-charset post-ext query
fields-title fields-empty included-fields inline-author inline-books
self-author self-books self-unassigned client-id create-type patch-type
patch-id create-ref patch-ref atomic replace
""".split())


class Baseline(unittest.TestCase):
    def compare(self, adapter, expected):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "results.json"
            subprocess.run(
                [sys.executable, "tests/jsonapi/audit.py", adapter, "--report", str(report)],
                cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT)), check=True,
                stdout=subprocess.DEVNULL,
            )
            rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 48)
        self.assertEqual(len({r["key"] for r in rows}), len(rows))
        self.assertEqual({r["key"] for r in rows if not r["passed"]}, expected)

    def test_flask(self):
        self.compare("flask", SHARED)

    def test_fastapi(self):
        self.compare("fastapi", SHARED | {"sort", "location"})


if __name__ == "__main__":
    unittest.main()
