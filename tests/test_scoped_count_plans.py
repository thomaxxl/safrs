"""Small real-SQL fixtures for count plans, scoped pagination and fallbacks."""

from contextlib import nullcontext
from contextvars import Context, ContextVar
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine, event, func, select, text
from sqlalchemy.exc import CompileError, InvalidRequestError
from sqlalchemy.orm import Query, aliased, joinedload, scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

import safrs
from safrs import SAFRSBase, SafrsApi
from safrs.query_count import count_query_rows


tenant = ContextVar("count_plan_tenant", default=1)
db = SQLAlchemy()


class TenantScope:
    @classmethod
    def _s_query_scope(cls, query):
        if isinstance(query, list):
            return [item for item in query if item.tenant_id == tenant.get()]
        return query.filter(cls.tenant_id == tenant.get())


class PlanItem(TenantScope, SAFRSBase, db.Model):
    __tablename__ = "scoped_count_items"
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, nullable=False, index=True)
    score = db.Column(db.Integer, nullable=False)
    payload = db.Column(db.String(1024), nullable=False)
    children = db.relationship("PlanChild", back_populates="parent")


class PlanChild(TenantScope, SAFRSBase, db.Model):
    __tablename__ = "scoped_count_children"
    id = db.Column(db.Integer, primary_key=True)
    tenant_id = db.Column(db.Integer, nullable=False, index=True)
    item_id = db.Column(db.Integer, db.ForeignKey(PlanItem.id), nullable=False, index=True)
    score = db.Column(db.Integer, nullable=False)
    parent = db.relationship(PlanItem, back_populates="children")


def seed(engine):
    db.metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(PlanItem.__table__.insert(), [
            {"id": n, "tenant_id": n % 2 + 1, "score": (n * 7) % 31, "payload": "x" * 1024}
            for n in range(1, 33)
        ])
        connection.execute(PlanChild.__table__.insert(), [
            {"id": n * 10 + k, "tenant_id": n % 2 + 1, "item_id": n, "score": k}
            for n in range(1, 33) for k in (0, 1)
        ])


@pytest.fixture
def count_session():
    engine = create_engine("sqlite://")
    seed(engine)
    try:
        with sessionmaker(bind=engine)() as session:
            yield session
    finally:
        engine.dispose()


def capture_sql(session, operation):
    statements = []
    def capture(_conn, _cursor, statement, parameters, *_args):
        statements.append((statement, parameters))
    engine = session.get_bind(mapper=PlanItem)
    event.listen(engine, "before_cursor_execute", capture)
    try:
        result = operation()
    finally:
        event.remove(engine, "before_cursor_execute", capture)
    return result, statements


@pytest.mark.parametrize("shape", ["simple", "descending", "nulls", "joined", "eager", "alias"])
def test_count_omits_only_outer_ordering_and_keeps_scoped_sql_rows(count_session, shape):
    session = count_session
    query = session.query(PlanItem).filter(PlanItem.tenant_id == 1).order_by(PlanItem.score, PlanItem.id)
    if shape == "descending":
        query = query.order_by(None).order_by(PlanItem.score.desc(), PlanItem.id.asc())
    elif shape == "nulls":
        query = query.order_by(None).order_by(PlanItem.score.desc().nulls_last())
    elif shape == "joined":
        query = query.join(PlanChild)
    elif shape == "eager":
        query = query.options(joinedload(PlanItem.children))
    elif shape == "alias":
        item = aliased(PlanItem)
        query = session.query(item).filter(item.tenant_id == 1).order_by(item.score)
    expected, original = capture_sql(session, query.count)
    actual, optimized = capture_sql(session, lambda: count_query_rows(query))
    assert actual == expected == (32 if shape == "joined" else 16)
    assert len(original) == len(optimized) == 1
    assert "ORDER BY" in original[0][0]
    assert "ORDER BY" not in optimized[0][0]
    assert "tenant_id =" in optimized[0][0]
    assert "ORDER BY" in str(query.statement)
    assert len(query.all()) == 16


@pytest.mark.parametrize("shape", [
    "limit", "limit-zero", "offset", "distinct", "grouped", "having",
    "scalar", "multiple-entities", "function-order", "text-order", "label-order",
    "negative-order", "for-update", "no-order",
])
def test_complex_count_semantics_keep_original_sql(count_session, shape):
    session = count_session
    query = session.query(PlanItem).filter(PlanItem.tenant_id == 1).order_by(PlanItem.score)
    if shape == "limit":
        query = query.limit(3)
    elif shape == "limit-zero":
        query = query.limit(0)
    elif shape == "offset":
        query = query.offset(3)
    elif shape == "distinct":
        query = query.distinct()
    elif shape == "grouped":
        query = query.group_by(PlanItem.tenant_id)
    elif shape == "having":
        query = query.group_by(PlanItem.tenant_id).having(func.count(PlanItem.id) > 1)
    elif shape == "scalar":
        query = query.with_entities(PlanItem.score)
    elif shape == "multiple-entities":
        query = query.with_entities(PlanItem, PlanChild).join(PlanChild)
    elif shape == "function-order":
        query = query.order_by(None).order_by(func.abs(PlanItem.score))
    elif shape == "text-order":
        query = query.order_by(None).order_by(text("score DESC"))
    elif shape == "label-order":
        query = query.order_by(None).order_by("score")
    elif shape == "negative-order":
        query = query.order_by(None).order_by(-PlanItem.score)
    elif shape == "for-update":
        query = query.with_for_update()
    elif shape == "no-order":
        query = query.order_by(None)
    expected, original = capture_sql(session, query.count)
    actual, preserved = capture_sql(session, lambda: count_query_rows(query))
    assert actual == expected
    assert original == preserved


def test_custom_query_count_and_instance_hooks_are_called_once(count_session, monkeypatch):
    session = count_session
    calls = []
    class CustomQuery(Query):
        def count(self):
            calls.append("class")
            return super().count() + 100
    query = CustomQuery(PlanItem, session=session).order_by(PlanItem.score)
    assert count_query_rows(query) == 132
    assert calls == ["class"]
    ordinary = session.query(PlanItem).order_by(PlanItem.score)
    monkeypatch.setattr(ordinary, "count", lambda: calls.append("instance") or 7)
    assert count_query_rows(ordinary) == 7
    assert calls == ["class", "instance"]


def test_instance_order_by_override_is_not_called(count_session, monkeypatch):
    query = count_session.query(PlanItem).order_by(PlanItem.score)
    def unexpected(*_args):
        raise AssertionError("custom order_by must not be called by the count optimization")
    monkeypatch.setattr(query, "order_by", unexpected)
    result, statements = capture_sql(count_session, lambda: count_query_rows(query))
    assert result == 32 and "ORDER BY" in statements[0][0]


def test_custom_compile_scope_keeps_original_query_shape(count_session):
    def scope(query):
        return query.filter(PlanItem.tenant_id == 1)
    event.listen(Query, "before_compile", scope, retval=True)
    try:
        query = count_session.query(PlanItem).order_by(PlanItem.score)
        expected, original = capture_sql(count_session, query.count)
        actual, preserved = capture_sql(count_session, lambda: count_query_rows(query))
        assert actual == expected == 16
        assert original == preserved
    finally:
        event.remove(Query, "before_compile", scope)


def test_raw_statement_and_invalid_ordering_errors_are_preserved(count_session):
    query = count_session.query(PlanItem).from_statement(select(PlanItem))
    for operation in (query.count, lambda: count_query_rows(query)):
        with pytest.raises(InvalidRequestError):
            operation()
    invalid = count_session.query(PlanItem).order_by("missing_column")
    for operation in (invalid.count, lambda: count_query_rows(invalid)):
        with pytest.raises(CompileError):
            operation()


def test_count_keeps_target_bind_routing():
    first, second = create_engine("sqlite://"), create_engine("sqlite://")
    for engine, size in ((first, 2), (second, 7)):
        db.metadata.create_all(engine)
        with engine.begin() as connection:
            connection.execute(PlanItem.__table__.insert(), [
                {"id": n, "tenant_id": 1, "score": n, "payload": "fixture"} for n in range(1, size + 1)
            ])
    try:
        with sessionmaker(bind=first, binds={PlanItem: second})() as session:
            assert count_query_rows(session.query(PlanItem).order_by(PlanItem.score)) == 7
    finally:
        first.dispose()
        second.dispose()


def test_registered_authorization_predicates_remain_in_count(count_session):
    from safrs import AuthContext, AuthorizationRegistry
    from safrs.authorization import apply_authorization_scope
    from safrs.jsonapi_context import JsonApiContext, set_jsonapi_context, reset_jsonapi_context
    session = count_session
    registry = AuthorizationRegistry(metadata=db.metadata, table_name="scoped_count_grants")
    registry.register(PlanItem, key="count.plan.item", tenant_column=PlanItem.tenant_id)
    registry.freeze()
    db.metadata.create_all(session.get_bind())
    for identifier in (2, 4):
        registry.grant(session, scope_key="tenant:1", subject_key="reader", Model=PlanItem,
                       action="read", object_id=identifier, tenant_id="1")
    session.commit()
    def execute():
        token = set_jsonapi_context(JsonApiContext(
            query_params={}, authorization_registry=registry,
            authorization_context=AuthContext("tenant:1", ("reader",), "1"),
        ))
        try:
            query = apply_authorization_scope(PlanItem, session.query(PlanItem).order_by(PlanItem.score))
            expected = query.count()
            actual, statements = capture_sql(session, lambda: count_query_rows(query))
            assert actual == expected == 2
            assert "EXISTS" in statements[0][0].upper()
            assert "ORDER BY" not in statements[0][0]
        finally:
            reset_jsonapi_context(token)
    Context().run(execute)


@pytest.fixture(scope="module", params=["flask", "fastapi"])
def plan_api(request):
    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr(safrs, "DB", safrs.DB)
        monkeypatch.setattr(safrs.SAFRS, "DEFAULT_INCLUDED", "")
        monkeypatch.setattr(safrs.SAFRS, "OPTIMIZED_LOADING", True)
        if request.param == "flask":
            app = Flask("scoped-count-plans")
            app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", TESTING=True, DEFAULT_INCLUDED="")
            db.init_app(app)
            with app.app_context():
                engine = db.engine
                seed(engine)
                api = SafrsApi(app, app_db=db, swaggerui_blueprint=False)
                for model in (PlanItem, PlanChild):
                    api.expose_object(model)
            try:
                yield SimpleNamespace(backend="flask", app=app, engine=engine, client=app.test_client(), database=db)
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
            api = SafrsFastAPI(app, app_db=database)
            for model in (PlanItem, PlanChild):
                api.expose_object(model)
            try:
                with TestClient(app) as client:
                    yield SimpleNamespace(backend="fastapi", app=app, engine=engine, client=client, database=database)
            finally:
                database.session.remove()
                engine.dispose()


def api_get(harness, path="/scoped_count_items/", *, params=None, principal=1, legacy=False, status=200):
    def execute():
        tenant_token = tenant.set(principal)
        statements = []
        def capture(_conn, _cursor, statement, parameters, *_args):
            statements.append((statement, parameters))
        event.listen(harness.engine, "before_cursor_execute", capture)
        try:
            if harness.backend == "flask":
                response = harness.client.get(path, query_string=params or {})
                body = response.data
            else:
                response = harness.client.get(path.rstrip("/"), params=params or {})
                body = response.content
            assert response.status_code == status, body.decode()
            return json.loads(body), statements
        finally:
            tenant.reset(tenant_token)
            event.remove(harness.engine, "before_cursor_execute", capture)
    with patch("safrs.jsonapi_formatting.count_query_rows", lambda query: int(query.count())) if legacy else nullcontext():
        with patch("safrs.fastapi.api.count_query_rows", lambda query: int(query.count())) if legacy else nullcontext():
            return Context().run(execute)


def normalized(document):
    return {**document, "included": sorted(document.get("included", []), key=lambda row: (row["type"], row["id"]))}


@pytest.mark.parametrize("variant", ["plain", "include", "offset", "empty-page", "hidden-tenant", "json-filter", "relationship"])
def test_both_adapters_preserve_scoped_pages_and_remove_count_sort(plan_api, variant):
    params = {"sort": "-score,id", "page[limit]": 5}
    path = "/scoped_count_items/"
    if variant == "include":
        params["include"] = "children"
    elif variant == "offset":
        params["page[offset]"] = 3
    elif variant == "empty-page":
        params["page[offset]"] = 1000
    elif variant == "hidden-tenant":
        params["filter[tenant_id]"] = 2
    elif variant == "json-filter":
        params["filter"] = json.dumps({"name": "score", "op": "ge", "val": 5})
    elif variant == "relationship":
        path = "/scoped_count_items/2/children"
        params["page[limit]"] = 1
    legacy, old_sql = api_get(plan_api, path, params=params, legacy=True)
    candidate, new_sql = api_get(plan_api, path, params=params)
    assert normalized(candidate) == normalized(legacy)
    old_counts = [sql for sql, _ in old_sql if sql.lstrip().lower().startswith("select count(")]
    new_counts = [sql for sql, _ in new_sql if sql.lstrip().lower().startswith("select count(")]
    assert len(old_counts) == len(new_counts) == 1
    assert "ORDER BY" in old_counts[0]
    assert "ORDER BY" not in new_counts[0]
    assert any("ORDER BY" in sql for sql, _ in new_sql if sql not in new_counts)
    assert all(row["attributes"]["tenant_id"] == 1 for row in candidate["data"])


def test_alternating_principals_keep_independent_counts_and_pages(plan_api):
    for principal in (1, 2, 1):
        doc, _ = api_get(plan_api, params={"sort": "score", "page[limit]": 4}, principal=principal)
        assert doc["meta"]["total"] == 16
        assert len(doc["data"]) == 4
        assert all(row["attributes"]["tenant_id"] == principal for row in doc["data"])


def test_resource_policy_rejection_happens_before_count(plan_api, monkeypatch):
    monkeypatch.setattr(PlanItem, "_s_check_instance_access", lambda self, action: self.id != 32)
    doc, statements = api_get(plan_api, params={"sort": "-score,id", "page[limit]": 1}, status=403)
    assert "data" not in doc
    assert not any(sql.lstrip().lower().startswith("select count(") for sql, _ in statements)


def test_python_authorization_scan_bound_is_preserved(plan_api, monkeypatch):
    monkeypatch.setattr(PlanItem, "_s_check_instance_access", lambda self, action: True)
    monkeypatch.setattr(safrs.SAFRS, "MAX_AUTHORIZATION_SCAN", 4)
    if plan_api.backend == "flask":
        monkeypatch.setitem(plan_api.app.config, "MAX_AUTHORIZATION_SCAN", 4)
    doc, statements = api_get(plan_api, params={"sort": "score"}, status=400)
    assert "data" not in doc
    assert not any(sql.lstrip().lower().startswith("select count(") for sql, _ in statements)
