"""Metadata fast paths preserve permissions, field order, and extension hooks."""

from __future__ import annotations

from contextlib import ExitStack
from contextvars import Context, ContextVar
import cProfile
from datetime import datetime
from decimal import Decimal
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from flask import Flask
from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String, create_engine
from sqlalchemy.ext.hybrid import Comparator, hybrid_property
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

from safrs import SAFRSBase, jsonapi_attr
import safrs.base as base_module
from safrs.jsonapi_context import JsonApiContext, reset_jsonapi_context, set_jsonapi_context
from safrs.runtime import bind_db
from safrs.safrs_init import SAFRSRequest
from safrs.util import classproperty


Base = declarative_base()
role = ContextVar("serialization_test_role", default="reader")
trace = ContextVar("serialization_test_trace", default=None)


class Permissions:
    def __get__(self, instance, owner):
        subject = owner if instance is None else instance

        def check(name, permission="r"):
            calls = trace.get()
            if calls is not None:
                calls.append(("class" if instance is None else instance.id, name, permission))
            return name != "secret" or (
                role.get() == "admin" and (isinstance(subject, type) or subject.id == 1)
            )

        return check


class ComputedMixin:
    @jsonapi_attr
    def summary(self):
        return f"{role.get()}:{self.public}"

    @jsonapi_attr(write_only=True)
    def password(self):
        raise AssertionError("write-only getter must never execute")


class MetadataRelated(SAFRSBase, Base):
    __tablename__ = "metadata_related"
    id = Column(Integer, primary_key=True)


class MetadataRow(ComputedMixin, SAFRSBase, Base):
    __tablename__ = "metadata_rows"
    id = Column(Integer, primary_key=True)
    public = Column(String)
    secret = Column(String)
    label = Column("database_label", String)
    amount = Column(Numeric(10, 2))
    created = Column(DateTime)
    related_id = Column(Integer, ForeignKey(MetadataRelated.id))
    related = relationship(MetadataRelated)
    _s_check_perm = Permissions()


class ValueEncoder(json.JSONEncoder):
    def default(self, value):
        if isinstance(value, Decimal):
            return f"money:{value}"
        if isinstance(value, datetime):
            return f"date:{value.isoformat()}"
        return super().default(value)


@pytest.fixture
def database():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(MetadataRow.__table__.insert(), [
            {
                "id": identifier, "public": f"row-{identifier}", "secret": f"secret-{identifier}",
                "database_label": "mapped", "amount": Decimal("12.50"),
                "created": datetime(2026, 1, 2, 3, 4, 5),
            }
            for identifier in (1, 2)
        ])
    with sessionmaker(bind=engine)() as session:
        yield session
    engine.dispose()


def serialize(session, backend, principal, sparse):
    def execute():
        with ExitStack() as stack:
            token = role.set(principal)
            stack.callback(role.reset, token)
            calls = []
            token = trace.set(calls)
            stack.callback(trace.reset, token)
            stack.enter_context(bind_db(SimpleNamespace(session=session, Model=Base)))
            fields = {"fields[MetadataRow]": "public,summary,amount"} if sparse else {}
            if backend == "flask":
                app = Flask(__name__)
                app.request_class = SAFRSRequest
                app.json_encoder = ValueEncoder
                stack.enter_context(app.test_request_context("/", query_string=fields))
            else:
                token = set_jsonapi_context(JsonApiContext(query_params=fields))
                stack.callback(reset_jsonapi_context, token)
            rows = session.query(MetadataRow).order_by(MetadataRow.id).all()
            # Read the actual shared instance serializer used by both adapters.
            return [row._s_jsonapi_attrs for row in rows], calls

    # The example harness can leave a session-scoped Flask request open.
    return Context().run(execute)


@pytest.mark.parametrize("backend", ["flask", "fastapi"])
@pytest.mark.parametrize("principal", ["reader", "admin"])
@pytest.mark.parametrize("sparse", [False, True])
def test_serialization_matches_proxy_path_and_preserves_every_permission_call(
    database, monkeypatch, backend, principal, sparse
):
    with monkeypatch.context() as patch:
        patch.setattr(base_module, "_class_metadata", getattr)
        expected, expected_calls = serialize(database, backend, principal, sparse)
    actual, actual_calls = serialize(database, backend, principal, sparse)
    assert actual == expected
    assert [list(row) for row in actual] == [list(row) for row in expected]
    assert actual_calls == expected_calls
    assert actual_calls
    assert all("password" not in row for row in actual)
    assert actual[0]["summary"] == f"{principal}:row-1"
    if sparse:
        assert all(set(row) == {"public", "summary", "amount"} for row in actual)
    else:
        assert ("secret" in actual[0]) == (principal == "admin")
        assert "secret" not in actual[1]
        assert actual[0]["label"] == "mapped"
        assert "database_label" not in actual[0]
        assert actual[0]["created"] == (
            "date:2026-01-02T03:04:05" if backend == "flask" else datetime(2026, 1, 2, 3, 4, 5)
        )
    assert actual[0]["amount"] == (
        "money:12.50" if backend == "flask" else Decimal("12.50")
    )


@pytest.mark.parametrize("backend", ["flask", "fastapi"])
def test_switching_principals_does_not_reuse_permission_filtered_metadata(database, backend):
    for principal in ("admin", "reader", "admin", "reader"):
        rows, _ = serialize(database, backend, principal, False)
        assert ("secret" in rows[0]) == (principal == "admin")
        assert "secret" not in rows[1]
        assert rows[0]["summary"] == f"{principal}:row-1"


@pytest.mark.parametrize("backend", ["flask", "fastapi"])
def test_serialization_constructs_fewer_expression_proxies(database, monkeypatch, backend, record_property):
    # Count actual SQLAlchemy proxy construction, not elapsed time. Other
    # legitimate hybrids may still create proxies; internal metadata needs fewer.
    proxy_code = SAFRSBase.__dict__["_s_jsonapi_attrs"]._expr_comparator.__code__

    def proxy_calls():
        profiler = cProfile.Profile()
        profiler.runcall(serialize, database, backend, "admin", False)
        return sum(item.callcount for item in profiler.getstats() if item.code is proxy_code)

    with monkeypatch.context() as override:
        override.setattr(base_module, "_class_metadata", getattr)
        original_count = proxy_calls()
    optimized_count = proxy_calls()
    record_property("original_expression_proxies", original_count)
    record_property("optimized_expression_proxies", optimized_count)
    assert 0 <= optimized_count < original_count


@pytest.mark.parametrize("name", ["_s_jsonapi_attrs", "_s_relationships"])
def test_application_mapping_override_is_read_fresh(name):
    class Application(SAFRSBase):
        pass

    first = {"first": object()}
    second = {"second": object()}
    setattr(Application, name, first)
    assert base_module._class_metadata(Application, name) is first
    setattr(Application, name, second)
    assert base_module._class_metadata(Application, name) is second


def test_application_hybrid_override_keeps_its_expression():
    calls = []

    class Application(SAFRSBase):
        @hybrid_property
        def _s_jsonapi_attrs(self):
            return {}

        @_s_jsonapi_attrs.expression
        def _s_jsonapi_attrs(cls):
            calls.append(cls)
            return {"overridden": object()}

    assert list(base_module._class_metadata(Application, "_s_jsonapi_attrs").keys()) == ["overridden"]
    assert calls == [Application]


def test_custom_metaclass_metadata_access_is_preserved():
    class ApplicationMeta(type):
        def __getattribute__(cls, name):
            if name == "_s_jsonapi_attrs":
                return {"intercepted": 1}
            return super().__getattribute__(name)

    class Application(SAFRSBase, metaclass=ApplicationMeta):
        pass

    assert base_module._class_metadata(Application, "_s_jsonapi_attrs") == {"intercepted": 1}


def test_dynamic_metaclass_metadata_access_is_preserved():
    class ApplicationMeta(type):
        def __getattr__(cls, name):
            if name == "_s_jsonapi_attrs":
                return {"dynamic": 1}
            raise AttributeError(name)

    class Application(metaclass=ApplicationMeta):
        pass

    assert base_module._class_metadata(Application, "_s_jsonapi_attrs") == {"dynamic": 1}


def test_unexpected_metadata_inspection_failures_propagate():
    with patch.object(base_module.inspect, "getattr_static", side_effect=RuntimeError("inspection failed")):
        with pytest.raises(RuntimeError, match="inspection failed"):
            base_module._class_metadata(MetadataRow, "_s_jsonapi_attrs")


def test_metaclass_fallback_handles_expression_attribute_errors_once():
    calls = []

    class ApplicationMeta(type):
        def __getattr__(cls, name):
            if name == "_s_jsonapi_attrs":
                return {"fallback": 1}
            raise AttributeError(name)

    class Application(SAFRSBase, metaclass=ApplicationMeta):
        @classproperty
        def _s_columns(cls):
            calls.append("columns")
            raise AttributeError("unavailable columns")

    assert base_module._class_metadata(Application, "_s_jsonapi_attrs") == {"fallback": 1}
    assert calls == ["columns"]


def test_custom_comparator_on_base_metadata_is_preserved():
    class MappingComparator(Comparator):
        def keys(self):
            return {"comparator": 1}.keys()

    descriptor = hybrid_property(lambda self: {})
    descriptor = descriptor.expression(lambda cls: {"wrong-expression": 1})
    descriptor = descriptor.comparator(lambda cls: MappingComparator({}))
    with patch.object(SAFRSBase, "_s_relationships", descriptor):
        assert list(base_module._class_metadata(MetadataRow, "_s_relationships").keys()) == ["comparator"]


def test_custom_descriptor_get_is_not_bypassed():
    class ApplicationProperty(hybrid_property):
        def __get__(self, instance, owner=None):
            return {"descriptor-get": 1}

    descriptor = ApplicationProperty(lambda self: {})
    descriptor = descriptor.expression(lambda cls: {"wrong-expression": 1})
    with patch.object(SAFRSBase, "_s_relationships", descriptor):
        assert base_module._class_metadata(MetadataRow, "_s_relationships") == {"descriptor-get": 1}


def test_builtin_hybrid_without_expression_keeps_normal_access():
    descriptor = hybrid_property(lambda self: {"getter": 1})
    with patch.object(SAFRSBase, "_s_relationships", descriptor):
        assert list(base_module._class_metadata(MetadataRow, "_s_relationships").keys()) == ["getter"]
