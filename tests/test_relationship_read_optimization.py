"""Real API, SQL and ORM-load regressions for relationship read optimizations."""

from contextlib import contextmanager
from contextvars import Context
from dataclasses import dataclass
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKeyConstraint, create_engine, event
from sqlalchemy.orm import Query, Session, scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

import safrs
from safrs import SAFRSBase, SafrsApi
from safrs.runtime import bind_db


db = SQLAlchemy()
association = db.Table(
    "read_opt_association",
    db.Column("parent_id", db.ForeignKey("read_opt_parent.id"), primary_key=True),
    db.Column("tag_id", db.ForeignKey("read_opt_tag.id"), primary_key=True),
)


class ReadParent(SAFRSBase, db.Model):
    __tablename__ = "read_opt_parent"
    id = db.Column(db.Integer, primary_key=True)
    children = db.relationship("ReadChild", back_populates="parent", order_by="ReadChild.id")
    dynamic_children = db.relationship("ReadChild", lazy="dynamic", viewonly=True, order_by="ReadChild.id.desc()")
    tags = db.relationship("ReadTag", secondary=association, order_by="ReadTag.id")
    no_children = db.relationship("ReadChild", lazy="noload", viewonly=True)
    raised_children = db.relationship("ReadChild", lazy="raise", viewonly=True)


class ReadChild(SAFRSBase, db.Model):
    __tablename__ = "read_opt_child"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40))
    parent_id = db.Column(db.Integer, db.ForeignKey(ReadParent.id), index=True)
    parent = db.relationship(ReadParent, back_populates="children")
    notes = db.relationship("ReadNote", order_by="ReadNote.id")


class ReadNote(SAFRSBase, db.Model):
    __tablename__ = "read_opt_note"
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey(ReadChild.id))


class ReadTag(SAFRSBase, db.Model):
    __tablename__ = "read_opt_tag"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40))


class CompositeParent(SAFRSBase, db.Model):
    __tablename__ = "read_opt_composite_parent"
    left = db.Column(db.Integer, primary_key=True)
    right = db.Column(db.Integer, primary_key=True)
    children = db.relationship("CompositeChild")
    dynamic_children = db.relationship("CompositeChild", lazy="dynamic", viewonly=True, order_by="CompositeChild.id")


class CompositeChild(SAFRSBase, db.Model):
    __tablename__ = "read_opt_composite_child"
    id = db.Column(db.Integer, primary_key=True)
    left = db.Column(db.Integer)
    right = db.Column(db.Integer)
    __table_args__ = (ForeignKeyConstraint([left, right], [CompositeParent.left, CompositeParent.right]),)


MODELS = (ReadParent, ReadChild, ReadNote, ReadTag, CompositeParent, CompositeChild)


@dataclass
class ReadHarness:
    backend: str
    engine: object
    database: object
    app: object
    api: object
    client: object

    @contextmanager
    def runtime(self):
        with bind_db(self.database):
            if self.backend == "flask":
                with self.app.app_context():
                    yield self.database.session
            else:
                yield self.database.session

    def get(self, path, params=None, status=200):
        def execute():
            with self.runtime() as session:
                session.remove()
            statements, loads = [], []

            def sql(_conn, _cursor, statement, *_args):
                statements.append(statement)

            def load(session, instance):
                if session.get_bind(mapper=type(instance)) is self.engine:
                    loads.append(instance)

            event.listen(self.engine, "before_cursor_execute", sql)
            event.listen(Session, "loaded_as_persistent", load)
            try:
                if self.backend == "flask":
                    response = self.client.get(path, query_string=params)
                    body = response.data
                else:
                    response = self.client.get(path) if "?" in path else self.client.get(path.rstrip("/"), params=params or {})
                    body = response.content
                assert response.status_code == status, body.decode()
                return json.loads(body), statements, loads
            finally:
                event.remove(self.engine, "before_cursor_execute", sql)
                event.remove(Session, "loaded_as_persistent", load)
        # The parent integration suite holds an ambient Flask request open.
        return Context().run(execute)


def seed(engine):
    db.metadata.create_all(engine)
    with engine.begin() as conn:
        conn.execute(ReadParent.__table__.insert(), [{"id": n} for n in (1, 2, 3)])
        conn.execute(ReadChild.__table__.insert(), [
            {"id": n, "name": f"child-{n:04}", "parent_id": 1} for n in range(1, 501)
        ] + [{"id": n, "name": f"child-{n:04}", "parent_id": 2} for n in range(1001, 1008)])
        conn.execute(ReadNote.__table__.insert(), [
            {"id": child * 10 + n, "child_id": child}
            for child in (1, 2, 3, 4, 5, 6, 1003, 1004) for n in range(1, 6)
        ])
        conn.execute(ReadTag.__table__.insert(), [{"id": n, "name": str(n)} for n in range(1, 9)])
        conn.execute(association.insert(), [{"parent_id": 1, "tag_id": n} for n in range(1, 9)])
        conn.execute(CompositeParent.__table__.insert(), [{"left": 1, "right": n} for n in (1, 2)])
        conn.execute(CompositeChild.__table__.insert(), [
            {"id": n * 10 + k, "left": 1, "right": n} for n in (1, 2) for k in range(1, 7)
        ])


@pytest.fixture(scope="module", params=["flask", "fastapi"])
def read_harness(request):
    with make_read_harness(request.param) as harness:
        yield harness


@pytest.fixture(scope="module", params=[
    ("flask", "strict"), ("fastapi", "strict"), ("flask", "legacy"), ("fastapi", "legacy"),
], ids=["flask-strict", "fastapi-strict", "flask-legacy", "fastapi-legacy"])
def count_harness(request):
    with make_read_harness(*request.param) as harness:
        yield harness


@contextmanager
def make_read_harness(backend, mode=None):
    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr(safrs, "DB", safrs.DB)
        monkeypatch.setattr(safrs.SAFRS, "DEFAULT_INCLUDED", "")
        monkeypatch.setattr(safrs.SAFRS, "OPTIMIZED_LOADING", True)
        monkeypatch.setattr(safrs.SAFRS, "DYNAMIC_INCLUDE_BATCHING", True)
        monkeypatch.setattr(safrs.SAFRS, "RELATIONSHIP_LOAD_STRATEGY", "joined")
        if backend == "flask":
            app = Flask(__name__)
            app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", TESTING=True, DEFAULT_INCLUDED="")
            db.init_app(app)
            with app.app_context():
                engine = db.engine
                seed(engine)
                api = SafrsApi(app, app_db=db, swaggerui_blueprint=False, jsonapi_mode=mode)
                for model in MODELS:
                    api.expose_object(model)
            harness = ReadHarness("flask", engine, db, app, api, app.test_client())
            try:
                yield harness
            finally:
                with app.app_context():
                    db.session.remove()
                engine.dispose()
        else:
            from fastapi import FastAPI
            from fastapi.testclient import TestClient
            from safrs.fastapi.api import SafrsFastAPI
            engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
            database = SimpleNamespace(session=scoped_session(sessionmaker(bind=engine), scopefunc=lambda: 1), Model=db.Model)
            seed(engine)
            app = FastAPI()
            api = SafrsFastAPI(app, app_db=database, jsonapi_mode=mode)
            for model in MODELS:
                api.expose_object(model)
            try:
                with TestClient(app) as client:
                    yield ReadHarness("fastapi", engine, database, app, api, client)
            finally:
                database.session.remove()
                engine.dispose()


def configure(harness, monkeypatch, name, value):
    monkeypatch.setattr(safrs.SAFRS, name, value, raising=False)
    if harness.backend == "flask":
        monkeypatch.setitem(harness.app.config, name, value)


def normalized(document):
    return {**document, "included": sorted(document.get("included", []), key=lambda item: (item["type"], item["id"]))}


@pytest.mark.parametrize("size", [5, 50, 500])
def test_relationship_pages_have_constant_sql_and_loads(read_harness, size):
    doc, sql, loads = read_harness.get("/read_opt_parent/1/children", {
        "filter": json.dumps({"name": "id", "op": "le", "val": size}),
        "sort": "id", "page[limit]": 5,
    })
    assert [row["id"] for row in doc["data"]] == [str(n) for n in range(1, 6)]
    assert len(sql) == 3
    assert len(loads) == 6


@pytest.mark.parametrize("relationship", ["children", "tags"])
@pytest.mark.parametrize("offset", [0, 3, 1000])
def test_sql_relationship_page_preserves_legacy_document(read_harness, monkeypatch, relationship, offset):
    params = {"sort": "-id", "page[limit]": 3, "page[offset]": offset}
    path = f"/read_opt_parent/1/{relationship}"
    candidate, _, _ = read_harness.get(path, params)
    with patch("safrs.jsonapi.relationship_query", return_value=None), patch("safrs.fastapi.api.relationship_query", return_value=None):
        legacy, _, _ = read_harness.get(path, params)
    assert candidate == legacy


def test_scope_is_applied_before_relationship_count_and_page(count_harness, monkeypatch):
    def scope(cls, query):
        return query.filter(cls.id % 2 == 0) if hasattr(query, "filter") else [item for item in query if item.id % 2 == 0]
    monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(scope))
    doc, sql, loads = count_harness.get("/read_opt_parent/1/children", {"page[limit]": 3, "sort": "id"})
    assert [row["id"] for row in doc["data"]] == ["2", "4", "6"]
    # Only legacy Flask reports page length for ordinary list relationships.
    legacy_list = count_harness.backend == "flask" and count_harness.api.jsonapi_mode == "legacy"
    assert doc["meta"]["total"] == doc["meta"]["count"] == (3 if legacy_list else 250)
    assert len(sql) == 3
    assert len(loads) == 4


@pytest.mark.parametrize("materialized", [False, True], ids=["sql", "list"])
def test_relationship_page_counts(count_harness, materialized, monkeypatch):
    """The same filtered membership drives the links and the strict total."""
    harness = count_harness
    strict = harness.api.jsonapi_mode == "strict"
    if materialized:
        module = "safrs.jsonapi" if harness.backend == "flask" else "safrs.fastapi.api"
        monkeypatch.setattr(module + ".relationship_query", lambda parent, rel: None)
    paths = ["/read_opt_parent/2/children"]
    if strict:
        paths.append("/read_opt_parent/2/relationships/children")
    # Parent 2 has seven children. The filter also matches 500 unrelated rows.
    params = {"filter": json.dumps({"name": "id", "op": "le", "val": 1005}),
              "sort": "id", "page[limit]": 3}
    for path in paths:
        for offset, expected in [(0, ["1001", "1002", "1003"]), (3, ["1004", "1005"]), (6, [])]:
            doc, _, _ = harness.get(path, {**params, "page[offset]": offset})
            assert [row["id"] for row in doc["data"]] == expected
            if "/relationships/" in path:
                assert all(set(row) == {"type", "id"} for row in doc["data"])
            total = len(expected) if harness.backend == "flask" and not strict else 5
            assert doc["meta"]["count"] == doc["meta"]["total"] == total
            assert doc["meta"]["limit"] == 3
            assert ("next" in doc["links"]) == (offset == 0)
            if offset == 0:
                assert "page[offset]=3" in doc["links"]["last"]


def test_dynamic_relationship_page_counts(count_harness):
    path = "/read_opt_parent/2/dynamic_children"
    doc, _, _ = count_harness.get(path, {"page[limit]": 3})
    assert len(doc["data"]) == 3
    assert doc["meta"]["count"] == doc["meta"]["total"] == 7
    doc, _, _ = count_harness.get(path, {
        "filter": json.dumps({"name": "id", "op": "le", "val": 1005}),
        "page[offset]": 3, "page[limit]": 3, "sort": "id",
    })
    assert [row["id"] for row in doc["data"]] == ["1004", "1005"]
    assert doc["meta"]["count"] == doc["meta"]["total"] == 5
    assert "next" not in doc["links"]


def test_relationship_json_filter_cannot_escape_parent(read_harness):
    doc, _, _ = read_harness.get("/read_opt_parent/1/children", {
        "filter": json.dumps({"name": "id", "op": "eq", "val": 1001}),
    })
    assert doc["data"] == []
    assert doc["meta"]["total"] == 0


def test_python_resource_policy_still_checks_rows_before_metadata(read_harness, monkeypatch):
    monkeypatch.setattr(ReadChild, "_s_check_instance_access", lambda self, action: self.id != 500)
    doc, _, _ = read_harness.get("/read_opt_parent/1/children", {"page[limit]": 3}, status=403)
    assert "data" not in doc


@pytest.mark.parametrize("strategy", ["joined", "selectin", "auto"])
@pytest.mark.parametrize("include", ["children,tags", "children.parent,children", "no_children"])
def test_public_loader_strategies_preserve_documents(read_harness, monkeypatch, strategy, include):
    params = {"include": include, "page[limit]": 3, "sort": "id"}
    expected, _, _ = read_harness.get("/read_opt_parent/", params)
    configure(read_harness, monkeypatch, "RELATIONSHIP_LOAD_STRATEGY", strategy)
    candidate, sql, _ = read_harness.get("/read_opt_parent/", params)
    assert normalized(candidate) == normalized(expected)
    if include == "children,tags":
        assert len(sql) == (2 if strategy == "joined" else 4)


def test_invalid_loader_strategy_fails_explicitly(read_harness, monkeypatch):
    configure(read_harness, monkeypatch, "RELATIONSHIP_LOAD_STRATEGY", "typo")
    read_harness.get("/read_opt_parent/", {"include": "children"}, status=400)


@pytest.mark.parametrize("limit", [0, 1, 3, 600])
def test_dynamic_batch_preserves_total_order_warning_and_per_parent_limit(read_harness, monkeypatch, limit):
    params = {"include": "dynamic_children.parent", "page[limit]": 3, "page[dynamic_children][limit]": limit, "sort": "id"}
    configure(read_harness, monkeypatch, "BIG_QUERY_THRESHOLD", 2)
    candidate, sql, loads = read_harness.get("/read_opt_parent/", params)
    configure(read_harness, monkeypatch, "DYNAMIC_INCLUDE_BATCHING", False)
    expected, old_sql, _ = read_harness.get("/read_opt_parent/", params)
    assert normalized(candidate) == normalized(expected)
    assert len(sql) <= 4
    assert len(old_sql) == 8
    effective_limit = max(limit, 1)
    assert len(loads) == 3 + min(500, effective_limit) + min(7, effective_limit)
    for resource, total in zip(candidate["data"], (500, 7, 0)):
        rel = resource["relationships"]["dynamic_children"]
        assert rel["meta"]["total"] == total
        assert len(rel["data"]) == min(total, effective_limit)


def test_dynamic_batch_custom_scope_falls_back_without_leaking(read_harness, monkeypatch):
    monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(lambda cls, query: query.filter(cls.id < 5)))
    doc, sql, _ = read_harness.get("/read_opt_parent/", {"include": "dynamic_children", "page[limit]": 3})
    assert [row["relationships"]["dynamic_children"]["meta"]["total"] for row in doc["data"]] == [4, 0, 0]
    assert {row["id"] for row in doc["included"]} == {"2", "3", "4"}
    assert len(sql) == 8


def test_dynamic_batch_python_policy_falls_back_and_rejects(read_harness, monkeypatch):
    monkeypatch.setattr(ReadChild, "_s_check_instance_access", lambda self, action: False)
    read_harness.get("/read_opt_parent/", {"include": "dynamic_children", "page[limit]": 3}, status=403)


def test_dynamic_batch_response_policy_is_preserved(read_harness, monkeypatch):
    def deny(*_args):
        return False
    monkeypatch.setitem(read_harness.api._response_authorizers, ReadChild, [deny])
    read_harness.get("/read_opt_parent/", {"include": "dynamic_children", "page[limit]": 3}, status=403)


def test_composite_relationship_page_is_bounded(read_harness):
    identifier = CompositeParent.id_type.get_id(SimpleNamespace(left=1, right=2))
    doc, sql, loads = read_harness.get(f"/read_opt_composite_parent/{identifier}/children", {"page[limit]": 2, "sort": "id"})
    assert [row["id"] for row in doc["data"]] == ["21", "22"]
    assert len(sql) == 3
    assert len(loads) == 3


def test_composite_dynamic_batch_preserves_partition_and_totals(read_harness, monkeypatch):
    params = {"include": "dynamic_children", "page[limit]": 2, "sort": "id"}
    candidate, sql, _ = read_harness.get("/read_opt_composite_parent/", params)
    configure(read_harness, monkeypatch, "DYNAMIC_INCLUDE_BATCHING", False)
    expected, _, _ = read_harness.get("/read_opt_composite_parent/", params)
    assert normalized(candidate) == normalized(expected)
    assert len(sql) == 4
    assert [[item["id"] for item in row["relationships"]["dynamic_children"]["data"]] for row in candidate["data"]] == [["11", "12"], ["21", "22"]]


def test_relationship_query_preserves_special_loaders_and_pending_changes(read_harness):
    from safrs.relationship_read import relationship_query

    def execute():
        with read_harness.runtime() as session:
            parent = session.get(ReadParent, 1)
            assert relationship_query(parent, ReadParent.no_children.property) is None
            assert relationship_query(parent, ReadParent.raised_children.property) is None
            assert relationship_query(parent, ReadParent.dynamic_children.property) is None
            parent.children.append(ReadChild(id=9999, name="pending"))
            assert relationship_query(parent, ReadParent.children.property) is None
            session.rollback()
            session.remove()
    Context().run(execute)


@pytest.fixture
def batch_operation():
    """Exercise batching eligibility in an isolated request/session context."""
    from safrs.jsonapi_context import JsonApiContext, set_jsonapi_context, reset_jsonapi_context
    from safrs.relationship_read import prepare_relationship_batches

    engine = create_engine("sqlite://")
    seed(engine)

    def run(callback):
        def execute():
            with sessionmaker(bind=engine)() as session, bind_db(SimpleNamespace(session=session, Model=db.Model)):
                ctx = JsonApiContext(query_params={}, is_read_request=True)
                token = set_jsonapi_context(ctx)
                try:
                    parents = session.query(ReadParent).order_by(ReadParent.id).all()
                    prepare_relationship_batches(parents)
                    return callback(session, parents, ctx, engine)
                finally:
                    reset_jsonapi_context(token)
        return Context().run(execute)
    try:
        yield run
    finally:
        engine.dispose()


@pytest.mark.parametrize("reason", [
    "no-state", "disabled", "negative-limit", "bad-limit", "ordinary-loader",
    "custom-scope", "parent-permissions", "registry", "response-policy",
    "extra-join", "custom-query", "custom-dynamic-query", "unknown-dialect",
    "old-sqlite", "unknown-sqlite", "old-mysql", "old-mariadb", "one-parent",
    "different-parents", "pending-change", "transient-parent", "null-join-key",
])
def test_dynamic_batch_eligibility_uses_safe_fallback(batch_operation, monkeypatch, reason):
    from safrs.relationship_read import batched_dynamic_relationship

    def execute(session, parents, ctx, engine):
        rel = ReadParent.dynamic_children.property
        limit = 3
        if reason == "no-state":
            ctx.relationship_batches = None
        elif reason == "disabled":
            monkeypatch.setattr(safrs.SAFRS, "ENABLE_RELATIONSHIPS", False)
        elif reason == "negative-limit":
            limit = -1
        elif reason == "bad-limit":
            limit = "3"
        elif reason == "ordinary-loader":
            rel = ReadParent.children.property
        elif reason == "custom-scope":
            monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(lambda cls, query: query))
        elif reason == "parent-permissions":
            monkeypatch.setattr(ReadParent, "_s_check_perm", lambda *_args: True)
        elif reason == "registry":
            ctx.authorization_registry = object()
        elif reason == "response-policy":
            ctx.resource_authorizer = lambda *_args: None
        elif reason == "extra-join":
            monkeypatch.setattr(rel, "primaryjoin", rel.primaryjoin & (ReadChild.id < 5))
        elif reason in {"custom-query", "custom-dynamic-query"}:
            class CustomCount(Query):
                def count(self):
                    return 999
            if reason == "custom-query":
                session._query_cls = CustomCount
            else:
                monkeypatch.setattr(rel, "query_class", CustomCount)
        elif reason == "unknown-dialect":
            monkeypatch.setattr(engine.dialect, "name", "unsupported")
        elif reason in {"old-sqlite", "unknown-sqlite", "old-mysql", "old-mariadb"}:
            dialect, version = {
                "old-sqlite": ("sqlite", (3, 24)), "unknown-sqlite": ("sqlite", None),
                "old-mysql": ("mysql", (5, 7)), "old-mariadb": ("mariadb", (10, 1)),
            }[reason]
            monkeypatch.setattr(engine.dialect, "name", dialect)
            monkeypatch.setattr(engine.dialect, "server_version_info", version)
        elif reason == "one-parent":
            ctx.relationship_batches["parents"] = parents[:1]
        elif reason == "different-parents":
            ctx.relationship_batches["parents"] = parents[1:]
        elif reason == "pending-change":
            session.add(ReadChild(id=9999, parent_id=1))
        elif reason == "transient-parent":
            ctx.relationship_batches["parents"].append(ReadParent(id=99))
        elif reason == "null-join-key":
            # A nullable local key must not turn SQL '= NULL' into 'IS NULL'.
            parents[2].__dict__["id"] = None
        assert batched_dynamic_relationship(parents[0], rel, limit) is None
        # Failed eligibility must not repeatedly inspect the whole response.
        assert batched_dynamic_relationship(parents[0], rel, limit) is None
    batch_operation(execute)


@pytest.mark.parametrize("limit", [0, 2])
def test_batch_is_bounded_and_does_not_mark_collections_loaded(batch_operation, limit):
    from safrs.relationship_read import batched_dynamic_relationship

    def execute(session, parents, ctx, engine):
        statements = []
        def sql(*args):
            statements.append(args[2])
        event.listen(engine, "before_cursor_execute", sql)
        try:
            results = [batched_dynamic_relationship(parent, ReadParent.dynamic_children.property, limit) for parent in parents]
            assert len(statements) == (1 if limit == 0 else 2)
            assert [total for _, total in results] == [500, 7, 0]
            assert [[row.id for row in items] for items, _ in results] == ([[], [], []] if limit == 0 else [[500, 499], [1007, 1006], []])
            assert all("children" not in parent.__dict__ for parent in parents)
            assert ctx.relationship_batches["results"] == {}
        finally:
            event.remove(engine, "before_cursor_execute", sql)
    batch_operation(execute)


def test_batch_splits_parent_groups_before_sql_parameter_limits(batch_operation):
    from safrs.relationship_read import batched_dynamic_relationship, prepare_relationship_batches

    def execute(session, parents, ctx, engine):
        session.execute(ReadParent.__table__.insert(), [{"id": n} for n in range(10, 230)])
        session.commit()
        parents = session.query(ReadParent).order_by(ReadParent.id).all()
        prepare_relationship_batches(parents)
        statements = []
        def sql(*args):
            statements.append(args[2])
        event.listen(engine, "before_cursor_execute", sql)
        try:
            results = [batched_dynamic_relationship(parent, ReadParent.dynamic_children.property, 2) for parent in parents]
            assert len(statements) == 4  # Two bounded batches, regardless of 223 parents.
            assert [total for _, total in results[:3]] == [500, 7, 0]
            assert all(total == 0 and items == [] for items, total in results[3:])
        finally:
            event.remove(engine, "before_cursor_execute", sql)
    batch_operation(execute)


def test_write_responses_do_not_prepare_batches(batch_operation):
    from safrs.relationship_read import prepare_relationship_batches

    def execute(session, parents, ctx, engine):
        ctx.is_read_request = False
        prepare_relationship_batches(parents)
        assert ctx.relationship_batches is None
    batch_operation(execute)


@pytest.mark.parametrize("dialect, version, joined", [("mssql", (16, 0), True), ("sqlite", (3, 14), True), ("sqlite", None, True), ("sqlite", (3, 45), False)])
def test_selectin_composite_key_dialect_fallback(batch_operation, monkeypatch, dialect, version, joined):
    from safrs.jsonapi_filters import create_query

    def execute(session, parents, ctx, engine):
        monkeypatch.setattr(safrs.SAFRS, "RELATIONSHIP_LOAD_STRATEGY", "selectin")
        ctx.query_params = {"include": "children"}
        monkeypatch.setattr(engine.dialect, "name", dialect)
        monkeypatch.setattr(engine.dialect, "server_version_info", version)
        statement = str(create_query(CompositeParent).statement)
        assert ("LEFT OUTER JOIN" in statement) is joined
    batch_operation(execute)


def test_target_bind_is_used_for_membership_and_dynamic_batches():
    from safrs.jsonapi_context import JsonApiContext, set_jsonapi_context, reset_jsonapi_context
    from safrs.relationship_read import batched_dynamic_relationship, prepare_relationship_batches, relationship_query

    def execute():
        source, target = create_engine("sqlite://"), create_engine("sqlite://")
        db.metadata.create_all(source)
        db.metadata.create_all(target)
        with source.begin() as conn:
            conn.execute(ReadParent.__table__.insert(), [{"id": 1}, {"id": 2}])
            conn.execute(ReadChild.__table__.insert(), [{"id": 99, "parent_id": 1}])
        with target.begin() as conn:
            conn.execute(ReadChild.__table__.insert(), [{"id": 1, "parent_id": 1}, {"id": 2, "parent_id": 2}])
        try:
            with sessionmaker(binds={ReadParent: source, ReadChild: target})() as session, bind_db(SimpleNamespace(session=session)):
                ctx = JsonApiContext(query_params={}, is_read_request=True)
                token = set_jsonapi_context(ctx)
                try:
                    parents = session.query(ReadParent).order_by(ReadParent.id).all()
                    assert [row.id for row in relationship_query(parents[0], ReadParent.children.property).all()] == [1]
                    prepare_relationship_batches(parents)
                    results = [batched_dynamic_relationship(parent, ReadParent.dynamic_children.property, 2) for parent in parents]
                    assert [[row.id for row in items] for items, _ in results] == [[1], [2]]
                finally:
                    reset_jsonapi_context(token)
        finally:
            source.dispose()
            target.dispose()
    Context().run(execute)


@pytest.mark.parametrize("reason", ["to-one", "custom-collection", "unmapped", "transient", "custom-descriptor"])
def test_membership_query_eligibility_fallbacks(batch_operation, monkeypatch, reason):
    from safrs.relationship_read import relationship_query

    def execute(session, parents, ctx, engine):
        parent, rel = parents[0], ReadParent.children.property
        if reason == "to-one":
            parent, rel = session.get(ReadChild, 1), ReadChild.parent.property
        elif reason == "custom-collection":
            monkeypatch.setattr(rel, "collection_class", set)
        elif reason == "unmapped":
            parent = object()
        elif reason == "transient":
            parent = ReadParent(id=900)
        elif reason == "custom-descriptor":
            monkeypatch.setattr(ReadParent, "children", property(lambda self: []))
        assert relationship_query(parent, rel) is None
    batch_operation(execute)


@pytest.mark.parametrize("change", ["scope", "pending", "flushed", "bulk-dml", "commit", "rollback", "limit", "disabled"])
def test_prefetched_rows_are_not_reused_after_semantic_changes(batch_operation, monkeypatch, change):
    from safrs.relationship_read import batched_dynamic_relationship

    def execute(session, parents, ctx, engine):
        rel = ReadParent.dynamic_children.property
        assert batched_dynamic_relationship(parents[0], rel, 2) is not None
        limit = 2
        if change == "scope":
            monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(lambda cls, query: query.filter(cls.id < 5)))
        elif change == "pending":
            session.add(ReadChild(id=9999, parent_id=2))
        elif change == "flushed":
            session.add(ReadChild(id=9999, parent_id=2))
            session.flush()
        elif change == "bulk-dml":
            session.execute(ReadChild.__table__.delete().where(ReadChild.parent_id == 2))
        elif change == "commit":
            session.commit()
        elif change == "rollback":
            session.rollback()
        elif change == "limit":
            limit = 3
        elif change == "disabled":
            monkeypatch.setattr(safrs.SAFRS, "DYNAMIC_INCLUDE_BATCHING", False)
        assert batched_dynamic_relationship(parents[1], rel, limit) is None
    batch_operation(execute)


def test_flask_and_programmatic_context_lifetimes(batch_operation):
    from safrs.jsonapi_context import set_jsonapi_context, reset_jsonapi_context
    from safrs.relationship_read import batched_dynamic_relationship, prepare_relationship_batches
    from flask import g

    def execute(session, parents, ctx, engine):
        token = set_jsonapi_context(None)
        try:
            prepare_relationship_batches(parents)
            assert batched_dynamic_relationship(parents[0], ReadParent.dynamic_children.property, 2) is None
            app = Flask("batch-lifetime")
            with app.test_request_context("/"):
                prepare_relationship_batches(parents)
                assert len(batched_dynamic_relationship(parents[0], ReadParent.dynamic_children.property, 2)[0]) == 2
                assert g._safrs_relationship_batches is not None
            with app.test_request_context("/"):
                assert batched_dynamic_relationship(parents[0], ReadParent.dynamic_children.property, 2) is None
        finally:
            reset_jsonapi_context(token)
    batch_operation(execute)


def test_joined_inheritance_dynamic_mapping_uses_original_path(batch_operation):
    from sqlalchemy import Column, ForeignKey, Integer
    from sqlalchemy.orm import declarative_base, relationship
    from safrs.relationship_read import batched_dynamic_relationship, prepare_relationship_batches

    base = declarative_base()
    class Parent(SAFRSBase, base):
        __tablename__ = "inherited_batch_parent"
        id = Column(Integer, primary_key=True)
        children = relationship("SubChild", lazy="dynamic")
    class Child(SAFRSBase, base):
        __tablename__ = "inherited_batch_child"
        id = Column(Integer, primary_key=True)
        parent_id = Column(Integer, ForeignKey(Parent.id))
    class SubChild(Child):
        __tablename__ = "inherited_batch_sub_child"
        id = Column(Integer, ForeignKey(Child.id), primary_key=True)

    def execute(session, parents, ctx, engine):
        base.metadata.create_all(engine)
        session.execute(Parent.__table__.insert(), [{"id": 1}, {"id": 2}])
        session.commit()
        parents = session.query(Parent).order_by(Parent.id).all()
        prepare_relationship_batches(parents)
        assert batched_dynamic_relationship(parents[0], Parent.children.property, 2) is None
    batch_operation(execute)


@pytest.mark.parametrize("composite", [False, True])
def test_materialized_relationship_filter_batches_unique_keys(batch_operation, composite):
    from safrs.jsonapi_formatting import jsonapi_filter_list

    def execute(session, parents, ctx, engine):
        model = CompositeParent if composite else ReadChild
        rows = session.query(model).all()
        statements = []
        def sql(*args):
            statements.append(args[2])
        event.listen(engine, "before_cursor_execute", sql)
        try:
            filtered = jsonapi_filter_list(rows + rows[:2])
            assert set(filtered) == set(rows)
            assert len(statements) == (1 if composite else 3)
        finally:
            event.remove(engine, "before_cursor_execute", sql)
    batch_operation(execute)


def test_materialized_relationship_preserves_custom_filter_calls(batch_operation, monkeypatch):
    from safrs.jsonapi_formatting import jsonapi_filter_list

    def execute(session, parents, ctx, engine):
        rows = session.query(ReadChild).filter(ReadChild.id <= 5).all()
        calls = []
        def custom_filter(cls):
            calls.append(cls)
            return rows[::2]
        monkeypatch.setattr(ReadChild, "jsonapi_filter", classmethod(custom_filter))
        assert set(jsonapi_filter_list(rows)) == set(rows[::2])
        assert len(calls) == len(rows)
    batch_operation(execute)


def test_materialized_relationship_keeps_nonstandard_inputs_and_queries(batch_operation, monkeypatch):
    from safrs.relationship_read import filter_materialized_relationship
    from safrs.util import classproperty

    def execute(session, parents, ctx, engine):
        row = session.get(ReadChild, 1)
        assert filter_materialized_relationship({row}) is None
        assert filter_materialized_relationship([]) == []
        assert filter_materialized_relationship([object()]) is None
        assert filter_materialized_relationship([row, parents[0]]) is None
        assert filter_materialized_relationship([ReadChild(id=9999, parent_id=1)]) is None
        monkeypatch.setattr(ReadChild, "_s_query", classproperty(lambda cls: session.query(cls).limit(1)))
        assert filter_materialized_relationship([row]) is None
    batch_operation(execute)


def test_pending_primary_and_foreign_key_edits_keep_legacy_collection_semantics(batch_operation):
    from safrs.jsonapi_formatting import jsonapi_filter_list
    from safrs.relationship_read import filter_materialized_relationship, relationship_query

    def execute(session, parents, ctx, engine):
        row = session.get(ReadChild, 1)
        row.id = 9001
        assert filter_materialized_relationship([row]) is None
        assert jsonapi_filter_list([row]) == [row]  # Autoflush uses the edited key.
        session.rollback()
        row = session.get(ReadChild, 1)
        row.parent_id = 2
        assert relationship_query(parents[0], ReadParent.children.property) is None
        session.rollback()
        row = session.get(ReadChild, 1)
        session.delete(row)
        assert filter_materialized_relationship([row]) is None
        assert jsonapi_filter_list([row]) == []
    batch_operation(execute)


def test_relationship_pagination_links_stay_on_parent_and_keep_nested_page(read_harness):
    from urllib.parse import urlsplit

    path = "/read_opt_parent/1/children"
    params = {"page[number]": "2", "page[size]": "2", "sort": "id",
              "include": "notes", "page[notes][offset]": "1", "page[notes][limit]": "2"}
    doc, _, _ = read_harness.get(path, params)
    assert [row["id"] for row in doc["data"]] == ["3", "4"]
    for key, expected in (("self", [3, 4]), ("first", [1, 2]), ("prev", [1, 2]), ("next", [5, 6]), ("last", [499, 500])):
        url = urlsplit(doc["links"][key])
        assert url.path.rstrip("/") == path
        page, _, _ = read_harness.get(doc["links"][key])
        assert [row["id"] for row in page["data"]] == list(map(str, expected))
        if key != "last":
            assert sorted(int(note["id"]) for note in page["included"]) == [
                child * 10 + index for child in expected for index in (2, 3)
            ]
        else:
            assert "next" not in page["links"]


@pytest.mark.parametrize("paging", [
    {"page[children][number]": 2, "page[children][size]": 2},
    {"page[children][offset]": 2, "page[children][limit]": 2},
])
def test_relationship_pagination_nested_per_parent(read_harness, paging):
    doc, _, _ = read_harness.get("/read_opt_parent/", {
        "sort": "id", "include": "children.notes", "page[limit]": 2, **paging,
        "page[notes][number]": 2, "page[notes][size]": 2,
    })
    assert [row["id"] for row in doc["data"]] == ["1", "2"]
    for parent, first, total in zip(doc["data"], (3, 1003), (500, 7)):
        children = parent["relationships"]["children"]
        assert [row["id"] for row in children["data"]] == [str(first), str(first + 1)]
        assert children["meta"]["total"] == total
    included = {(row["type"], row["id"]): row for row in doc["included"]}
    assert len(included) == len(doc["included"]) == 12
    for child in (3, 4, 1003, 1004):
        notes = included[(ReadChild._s_type, str(child))]["relationships"]["notes"]
        assert notes["meta"]["total"] == 5
        assert [item["id"] for item in notes["data"]] == [str(child * 10 + n) for n in (3, 4)]
        assert all((ReadNote._s_type, item["id"]) in included for item in notes["data"])


@pytest.mark.parametrize("offset", [2, 7, 501])
def test_relationship_pagination_dynamic_batch_matches_fallback(read_harness, monkeypatch, offset):
    params = {"include": "dynamic_children", "sort": "id", "page[limit]": 3,
              "page[dynamic_children][offset]": offset, "page[dynamic_children][limit]": 3}
    doc, sql, loads = read_harness.get("/read_opt_parent/", params)
    configure(read_harness, monkeypatch, "DYNAMIC_INCLUDE_BATCHING", False)
    fallback, _, _ = read_harness.get("/read_opt_parent/", params)
    assert normalized(doc) == normalized(fallback)
    assert len(sql) <= 4
    expected = [list(range(500, 0, -1)), list(range(1007, 1000, -1)), []]
    assert len(loads) == 3 + sum(len(ids[offset:offset + 3]) for ids in expected)
    for row, ids in zip(doc["data"], expected):
        rel = row["relationships"]["dynamic_children"]
        assert rel["meta"]["total"] == len(ids)
        assert [int(item["id"]) for item in rel["data"]] == ids[offset:offset + 3]


def test_relationship_pagination_scopes_before_offset(read_harness, monkeypatch):
    def even(cls, rows):
        return rows.filter(cls.id % 2 == 0) if hasattr(rows, "filter") else [r for r in rows if r.id % 2 == 0]

    monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(even))
    doc, _, _ = read_harness.get("/read_opt_parent/1/", {
        "include": "dynamic_children", "page[dynamic_children][offset]": 1, "page[dynamic_children][limit]": 2,
    })
    rel = doc["data"]["relationships"]["dynamic_children"]
    assert rel["meta"]["total"] == 250
    assert [row["id"] for row in rel["data"]] == ["498", "496"]


@pytest.mark.parametrize("params,expected", [
    ({"page[tags][number]": 2, "page[tags][size]": 2}, ["3", "4"]),
    ({"page[tags][offset]": 0, "page[tags][limit]": 1,
      "page[tags][number]": 2, "page[tags][size]": 2}, ["1"]),
    ({"page[tags][limit]": 2}, ["1", "2"]),
    ({"page[tags][offset]": 9}, []),
])
def test_relationship_pagination_many_to_many(read_harness, params, expected):
    doc, _, _ = read_harness.get("/read_opt_parent/1/", {"include": "tags", **params})
    rel = doc["data"]["relationships"]["tags"]
    assert rel["meta"]["total"] == 8
    assert [item["id"] for item in rel["data"]] == expected
    assert sorted(item["id"] for item in doc.get("included", [])) == expected


def test_relationship_pagination_preserves_existing_query_offset(read_harness, monkeypatch):
    monkeypatch.setattr(ReadChild, "_s_query_scope", classmethod(lambda cls, rows: rows.offset(2)))
    doc, _, _ = read_harness.get("/read_opt_parent/1/", {
        "include": "dynamic_children", "page[dynamic_children][offset]": 1, "page[dynamic_children][limit]": 2,
    })
    rel = doc["data"]["relationships"]["dynamic_children"]
    assert rel["meta"]["total"] == 498
    assert [row["id"] for row in rel["data"]] == ["497", "496"]


def test_relationship_pagination_parent_offset_is_independent(read_harness):
    doc, _, _ = read_harness.get("/read_opt_parent/", {
        "include": "children.notes", "sort": "id", "page[offset]": 1, "page[limit]": 1,
        "page[children][number]": 2, "page[children][size]": 2,
    })
    assert [row["id"] for row in doc["data"]] == ["2"]
    children = doc["data"][0]["relationships"]["children"]["data"]
    assert [row["id"] for row in children] == ["1003", "1004"]
    # Inherit the top-level limit but start at zero for each nested collection.
    assert sorted(row["id"] for row in doc["included"] if row["type"] == ReadNote._s_type) == ["10031", "10041"]


@pytest.mark.parametrize("bad", ["abc", "", "1.5", "0", "-1"])
@pytest.mark.parametrize("field", ["number", "size"])
def test_relationship_pagination_malformed_numbered_http(read_harness, field, bad):
    # A bad number defaults to the first page. A bad size leaves the limit intact.
    params = {"page[number]": "2", "page[size]": "2", "page[limit]": "3",
              f"page[{field}]": bad, "sort": "id"}
    limit = 2 if field == "number" else 3
    for path in ("/read_opt_parent/", "/read_opt_parent/1/children"):
        doc, _, _ = read_harness.get(path, params)
        assert [row["id"] for row in doc["data"]] == ["1", "2", "3"][:limit]
        assert doc["meta"]["limit"] == limit
        assert "errors" not in doc


@pytest.mark.parametrize("field", ["number", "size", "offset", "limit"])
def test_relationship_pagination_malformed_nested_http(read_harness, field):
    params = {"include": "children.notes", "sort": "id", "page[limit]": "1",
              "page[children][number]": "2", "page[children][size]": "2",
              "page[notes][number]": "2", "page[notes][size]": "2", f"page[notes][{field}]": "bad"}
    doc, _, _ = read_harness.get("/read_opt_parent/", params)
    assert [row["id"] for row in doc["data"]] == ["1"]
    children = doc["data"][0]["relationships"]["children"]["data"]
    assert [row["id"] for row in children] == ["3", "4"]
    indices = [1] if field in ("number", "size") else [3, 4]
    notes = sorted(int(row["id"]) for row in doc["included"] if row["type"] == ReadNote._s_type)
    assert notes == [child * 10 + index for child in (3, 4) for index in indices]


@pytest.mark.parametrize("ids,legacy_status,strict_status", [
    (["11", "999999"], 404, 404),
    (["11", "21"], 403, 403),
    (["11", ""], 400, 400),
    (["11"], 403, 200),
    ([], 403, 200),
    (["11", "12", "13", "14", "15"], 200, 200),
])
def test_resource_patch_checks_linkage_before_changing_attributes(read_harness, monkeypatch, ids, legacy_status, strict_status):
    status = strict_status if read_harness.api.jsonapi_mode == "strict" else legacy_status
    path = "/read_opt_child/1"
    before = read_harness.get(path, {"include": "notes"})[0]["data"]
    data = {
        "type": before["type"], "id": "1",
        "attributes": {"name": "new-name"},
        "relationships": {"notes": {"data": [{"type": ReadNote._s_type, "id": i} for i in ids]}},
    }
    checked = []

    def authorize(note, action):
        checked.append((note.id, action))
        return note.id != 21

    monkeypatch.setattr(ReadNote, "_s_check_instance_access", authorize)
    if read_harness.backend == "flask":
        path += "/"
    response = Context().run(
        read_harness.client.patch, path, json={"data": data},
        headers={"Content-Type": "application/vnd.api+json"},
    )
    try:
        assert response.status_code == status, response.get_data() if read_harness.backend == "flask" else response.content
        if "21" in ids:
            assert (21, "read") in checked
        after = read_harness.get("/read_opt_child/1", {"include": "notes"})[0]["data"]
        expected = data if status == 200 else before
        assert after["relationships"]["notes"]["data"] == expected["relationships"]["notes"]["data"]
        assert after["attributes"]["name"] == expected["attributes"]["name"]
    finally:
        # Strict PATCH may unlink notes. Restore the module-scoped fixture for the next case.
        original_ids = [int(item["id"]) for item in before["relationships"]["notes"]["data"]]
        with read_harness.engine.begin() as conn:
            conn.execute(ReadChild.__table__.update().where(ReadChild.id == 1).values(name=before["attributes"]["name"]))
            conn.execute(ReadNote.__table__.update().where(ReadNote.id.in_(original_ids)).values(child_id=1))
