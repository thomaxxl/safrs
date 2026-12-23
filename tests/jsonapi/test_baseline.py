"""Verify strict conformance and the observed legacy contract at 9119cfc."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
AUTHOR = {"type": "Author", "id": "1"}
BOOKS = [{"type": "Book", "id": str(i)} for i in (1, 2)]


def legacy_differences(adapter):
    """Actual observations for probes where 9119cfc differed from the draft."""
    differences = {
        "accept-charset": 200, "post-charset": 201, "accept-ext": 200, "post-ext": 201,
        "query": 200, "fields-title": ["author"], "fields-empty": ["author", "author_id", "title"],
        "included-fields": ["books"], "inline-author": [False, AUTHOR], "inline-books": [False, BOOKS],
        "self-author": [200, "full resources"], "self-books": [200, "full resources"],
        "self-unassigned": [404, "no document"], "related": [None, 200, "Ada"],
        "sparse-include": [["author", "title"], [["Author", "1"]]],
        "client-id": 201, "create-type": 400, "patch-type": 403, "patch-id": 400,
        "create-ref": 201, "atomic-create": [4, 3], "patch-ref": 200, "atomic": "New",
        "replace": [True, "New", "1"], "deny-link": [200, "New", AUTHOR],
        "deny-unlink": [200, "New", AUTHOR], "post-link": [201, dict(AUTHOR, id="3"), 3],
        "replace-many": [True, BOOKS], "clear": [True, AUTHOR],
    }
    if adapter == "fastapi":
        differences.update({
            "sort": 200, "self-unassigned": [404, "missing"], "patch-type": 400,
            "location": "/api/books/4/",
        })
    return differences


class Baseline(unittest.TestCase):
    def compare(self, adapter, mode):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "results.json"
            subprocess.run(
                [sys.executable, "tests/jsonapi/audit.py", adapter, "--mode", mode, "--report", str(report)],
                cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT)), check=True,
                stdout=subprocess.DEVNULL,
            )
            rows = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 56)
        self.assertEqual(len({r["key"] for r in rows}), len(rows))
        actual = {r["key"]: r["actual"] for r in rows if not r["passed"]}
        self.assertEqual(actual, legacy_differences(adapter) if mode == "legacy" else {})

    def test_flask(self):
        for mode in ("legacy", "strict"):
            with self.subTest(mode=mode):
                self.compare("flask", mode)

    def test_fastapi(self):
        for mode in ("legacy", "strict"):
            with self.subTest(mode=mode):
                self.compare("fastapi", mode)

    def test_flask_mode_precedence_and_isolation(self):
        import safrs
        from flask import Flask
        from flask_sqlalchemy import SQLAlchemy
        from safrs import SAFRSBase, SafrsApi

        db = SQLAlchemy()

        class ModeEntry(SAFRSBase, db.Model):
            __tablename__ = _s_collection_name = "mode_entries"
            id = db.Column(db.Integer, primary_key=True)

        def client(**kwargs):
            app = Flask(__name__)
            app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", SAFRS_JSONAPI_MODE="strict")
            db.init_app(app)
            with app.app_context():
                db.create_all()
                api = SafrsApi(app, app_db=db, swaggerui_blueprint=False, **kwargs)
                api.expose_object(ModeEntry)
            return app.test_client()

        with patch.object(safrs, "DB", safrs.DB), patch.dict(os.environ, SAFRS_JSONAPI_MODE="legacy"):
            strict = client()
            legacy = client(jsonapi_mode="legacy")
            for active, expected in ((strict, 400), (legacy, 200), (strict, 400)):
                self.assertEqual(active.get("/mode_entries/?bogus=1").status_code, expected)

    def test_default_and_invalid_modes(self):
        from safrs.jsonapi_protocol import resolve_jsonapi_mode

        with patch.dict(os.environ):
            os.environ.pop("SAFRS_JSONAPI_MODE", None)
            self.assertEqual(resolve_jsonapi_mode(), "legacy")
            os.environ["SAFRS_JSONAPI_MODE"] = "strict"
            self.assertEqual(resolve_jsonapi_mode(), "strict")
            self.assertEqual(resolve_jsonapi_mode("legacy"), "legacy")
            with self.assertRaises(ValueError):
                resolve_jsonapi_mode("strcit")


if __name__ == "__main__":
    unittest.main()
