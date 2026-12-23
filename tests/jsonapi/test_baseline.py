"""Require all JSON:API audit checks on each isolated adapter."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class Baseline(unittest.TestCase):
    def compare(self, adapter):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "results.json"
            subprocess.run(
                [sys.executable, "tests/jsonapi/audit.py", adapter, "--report", str(report)],
                cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT)), check=True,
                stdout=subprocess.DEVNULL,
            )
            rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 56)
        self.assertEqual(len({r["key"] for r in rows}), len(rows))
        self.assertEqual({r["key"] for r in rows if not r["passed"]}, set())

    def test_flask(self):
        self.compare("flask")

    def test_fastapi(self):
        self.compare("fastapi")


if __name__ == "__main__":
    unittest.main()
