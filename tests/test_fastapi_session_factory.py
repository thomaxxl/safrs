"""Two independent SAFRS applications exposing identical SQLAlchemy models."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextvars import copy_context
from threading import Barrier
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy import ForeignKey, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

import safrs
from safrs.fastapi import SafrsFastAPI


class Base(DeclarativeBase):
    pass


class Team(safrs.SAFRSBase, Base):
    __tablename__ = "Team"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    tasks: Mapped[list["Task"]] = relationship()
    dynamic_tasks = relationship("Task", lazy="dynamic", viewonly=True)


class Task(safrs.SAFRSBase, Base):
    __tablename__ = "Task"
    id: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str]
    team_id: Mapped[int] = mapped_column(ForeignKey("Team.id"))


@pytest.fixture
def apps(tmp_path, monkeypatch):
    legacy = SimpleNamespace(rollback=lambda: pytest.fail("unexpected global rollback"))
    monkeypatch.setattr(safrs, "DB", SimpleNamespace(session=legacy))
    engines, clients, opened, closed = [], [], [], []
    barrier = Barrier(2, timeout=5)

    class TrackedSession(Session):
        def __init__(self, **kw):
            super().__init__(**kw)
            opened.append(self)

        def close(self):
            closed.append(self)
            super().close()

    def create(name):
        engine = create_engine(f"sqlite:///{tmp_path / name}.db")
        engines.append(engine)
        Base.metadata.create_all(engine)
        with engine.begin() as conn:
            conn.execute(Team.__table__.insert(), [{"id": 1, "name": name}, {"id": 2, "name": "other"}])
            conn.execute(Task.__table__.insert(), [
                {"id": i, "team_id": 1 if i <= 6 else 2, "label": f"{name}-{i}"} for i in range(1, 8)
            ])
        factory = sessionmaker(engine, class_=TrackedSession)

        @event.listens_for(factory, "before_commit")
        def reject(session):
            if session.info.get("overlap"):
                barrier.wait()
            if session.info.get("reject"):
                raise ValueError("private")

        async def principal(request: Request):
            session = safrs.current_session()
            assert session.get_bind() is engine
            session.info.update(principal=name, reject="reject" in request.headers, overlap="overlap" in request.headers)

        app = FastAPI()
        api = SafrsFastAPI(app, prefix="/api", session_factory=factory, dependencies=[principal])
        for model in (Team, Task):
            api.expose_object(model)

        @app.get("/overlap", dependencies=api.default_dependencies)
        def overlap():
            barrier.wait()
            return [safrs.current_session().info["principal"], Team.get_instance("1").name]

        @app.get("/failure", dependencies=api.default_dependencies)
        def failure():
            raise RuntimeError("handler failed")

        return TestClient(app, raise_server_exceptions=False)

    try:
        clients.extend([create("north"), create("south")])
        yield clients
        assert safrs.current_session() is legacy
        assert opened and len(opened) == len(closed) == len(set(closed))
        assert set(opened) == set(closed)
        assert all(not s.in_transaction() for s in opened)
    finally:
        for client in clients:
            client.close()
        for engine in engines:
            engine.dispose()


def test_overlapping_apps_and_failure_cleanup(apps):
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda c: c.get("/overlap").json(), apps * 4))
    assert results == [["north", "north"], ["south", "south"]] * 4
    assert apps[0].get("/failure").status_code == 500
    assert apps[1].get("/api/Team/1").json()["data"]["attributes"]["name"] == "south"


@pytest.mark.parametrize("relationship_name", ["tasks", "dynamic_tasks"])
def test_parent_pages_and_includes(apps, relationship_name):
    for client, name in zip(apps, ("north", "south")):
        result = client.get("/api/Team/1?include=tasks").json()
        assert {obj["attributes"]["label"] for obj in result["included"]} == {f"{name}-{i}" for i in range(1, 7)}
        path = f"/api/Team/1/{relationship_name}"
        url = path + "?page[limit]=2&sort=id"
        labels = []
        for offset in (0, 2, 4):
            assert url.startswith(path)
            page = client.get(url).json()
            assert page["meta"]["count"] == 6
            assert f"page[offset]={offset}" in page["links"]["self"]
            labels.extend(row["attributes"]["label"] for row in page["data"])
            url = page["links"].get("next")
        assert url is None
        assert labels == [f"{name}-{i}" for i in range(1, 7)]


def test_standard_writes_and_rejected_commit(apps):
    a, b = apps
    path = "/api/Team"
    headers = {"Content-Type": "application/vnd.api+json"}
    data = {"type": "Team", "attributes": {"name": "new"}}
    with ThreadPoolExecutor(2) as pool:
        future = pool.submit(a.post, path, headers={**headers, "overlap": "1"}, json={"data": data})
        failed = b.post(path, headers={**headers, "overlap": "1", "reject": "1"}, json={"data": data})
        created = future.result()
    assert failed.status_code == 500, failed.text
    assert "private" not in failed.text
    assert created.status_code == 201, created.text
    data["id"] = created.json()["data"]["id"]
    url = path + "/" + data["id"]
    data["attributes"]["name"] = "changed"
    assert a.patch(url, headers=headers, json={"data": data}).status_code == 200
    assert a.get(url).json()["data"]["attributes"]["name"] == "changed"
    assert len(b.get(path).json()["data"]) == 2
    assert a.delete(url).status_code in (200, 204)
    assert len(a.get(path).json()["data"]) == 2


def test_copied_context_expires_and_outer_binding_is_restored():
    outer, inner = object(), object()
    with safrs.tx._bind_session(outer):
        with safrs.tx._bind_session(inner):
            context = copy_context()
            assert safrs.current_session() is inner
        assert safrs.current_session() is outer
        with pytest.raises(RuntimeError, match="expired"):
            context.run(safrs.current_session)


def test_cancelled_write_releases_session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'cancel.db'}")
    Base.metadata.create_all(engine)
    closed = []

    class TrackedSession(Session):
        def close(self):
            closed.append(self)
            super().close()

    app = FastAPI()
    api = SafrsFastAPI(app, session_factory=sessionmaker(engine, class_=TrackedSession))

    async def cancel_request():
        started = asyncio.Event()

        @app.post("/wait", dependencies=api.default_dependencies)
        async def wait():
            safrs.current_session().execute(Team.__table__.insert().values(id=1, name="cancelled"))
            api._note_write(Team)
            started.set()
            await asyncio.Event().wait()

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            task = asyncio.create_task(client.post("/wait"))
            await asyncio.wait_for(started.wait(), timeout=5)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

    try:
        asyncio.run(cancel_request())
        assert len(closed) == 1
        assert not closed[0].in_transaction()
        with Session(engine) as fresh:
            assert fresh.get(Team, 1) is None
    finally:
        engine.dispose()


@pytest.mark.parametrize("skip", ["constructor", "session"])
def test_external_cleanup_is_respected(skip):
    events = []
    session = SimpleNamespace(info={"_safrs_skip_cleanup": skip == "session"},
                              rollback=lambda: events.append("rollback"), close=lambda: events.append("close"))
    app = FastAPI()
    api = SafrsFastAPI(app, session_factory=lambda: session, cleanup_session=skip != "constructor")

    @app.get("/read", dependencies=api.default_dependencies)
    def read():
        assert safrs.current_session() is session
        return {}

    with TestClient(app) as client:
        assert client.get("/read").status_code == 200
    assert events == ["rollback"]
    assert session.info["_safrs_uow_active"] is False


def test_factory_failure_never_uses_legacy_session(monkeypatch):
    def fail():
        raise RuntimeError("unavailable")

    class Legacy:
        @property
        def session(self):
            pytest.fail("unexpected legacy session access")

    monkeypatch.setattr(safrs, "DB", Legacy())
    app = FastAPI()
    api = SafrsFastAPI(app, session_factory=fail)

    @app.get("/scoped", dependencies=api.default_dependencies)
    def scoped():
        pytest.fail("handler must not run")

    @app.get("/plain")
    def plain():
        fail()

    with TestClient(app, raise_server_exceptions=False) as client:
        for path in ("/scoped", "/plain"):
            assert client.get(path).status_code == 500
