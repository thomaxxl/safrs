"""Synthetic transaction tests using a real SQLite commit-time failure."""
from types import SimpleNamespace

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

import safrs
from safrs.fastapi import SafrsFastAPI


class RuleFailure(Exception):
    pass


class Manual:
    db_commit = False


@pytest.mark.parametrize("mode,status", [("ok", 200), ("constraint", 409), ("rule", 422), ("manual", 200)])
def test_transaction_boundary(tmp_path, monkeypatch, mode, status):
    engine = create_engine(f"sqlite:///{tmp_path / 'case.db'}")

    @event.listens_for(engine, "connect")
    def enable_fk(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    with engine.begin() as conn:
        conn.exec_driver_sql("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        conn.exec_driver_sql("INSERT INTO parent VALUES (1)")
        conn.exec_driver_sql("CREATE TABLE child (pid INTEGER REFERENCES parent(id) DEFERRABLE INITIALLY DEFERRED)")

    factory = sessionmaker(engine)
    session = factory()
    monkeypatch.setattr(safrs, "DB", SimpleNamespace(session=session))
    events = []

    @event.listens_for(session, "before_commit")
    def before_commit(_):
        events.append("commit")
        if mode == "rule":
            raise RuleFailure("private value")

    app = FastAPI()
    api = SafrsFastAPI(app, exception_handlers={RuleFailure: lambda exc: HTTPException(422, "Rule rejected")})

    @app.post("/change", dependencies=api.default_dependencies)
    def change():
        session.execute(text("INSERT INTO child VALUES (:pid)"), {"pid": 2 if mode == "constraint" else 1})
        api._note_write(Manual if mode == "manual" else object)
        api._note_write(object)
        events.append("handler")
        return {"ok": True}

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/change")
    assert response.status_code == status, response.text
    if status >= 400:
        assert response.json()["errors"][0]["status"] == str(status)
        assert "private value" not in response.text
    assert events == (["handler"] if mode == "manual" else ["handler", "commit"])
    assert not session.in_transaction()
    with factory() as fresh:
        assert fresh.scalar(text("SELECT count(*) FROM child")) == int(mode == "ok")
    engine.dispose()


def test_read_stream_keeps_session_until_last_chunk(monkeypatch):
    from fastapi.responses import StreamingResponse

    events = []
    session = SimpleNamespace(info={}, rollback=lambda: events.append("rollback"), close=lambda: events.append("close"))
    monkeypatch.setattr(safrs, "DB", SimpleNamespace(session=session))
    app = FastAPI()
    api = SafrsFastAPI(app)

    @app.get("/stream", dependencies=api.default_dependencies)
    def stream():
        def chunks():
            yield b"first"
            events.append("last")
            yield b"last"
        return StreamingResponse(chunks())

    with TestClient(app) as client:
        assert client.get("/stream").content == b"firstlast"
    assert events == ["last", "rollback", "close"]
