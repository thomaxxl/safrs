"""Real SQL regressions for dynamic include counts and warning semantics."""

from __future__ import annotations

from contextlib import ExitStack
from contextvars import Context
from types import SimpleNamespace
from typing import Any

import pytest
from flask import Flask, g
from sqlalchemy import Column, ForeignKey, Integer, create_engine, event
from sqlalchemy.orm import Query, declarative_base, relationship, sessionmaker

from safrs import AuthContext, AuthorizationRegistry, SAFRSBase
from safrs.jsonapi_context import JsonApiContext, reset_jsonapi_context, set_jsonapi_context
from safrs.runtime import bind_db
from safrs.safrs_init import SAFRSRequest


Base = declarative_base()


class CountParent(SAFRSBase, Base):
    __tablename__ = "include_count_parents"
    id = Column(Integer, primary_key=True)
    children = relationship("CountChild", lazy="dynamic", order_by="CountChild.id")


class CountChild(SAFRSBase, Base):
    __tablename__ = "include_count_children"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey(CountParent.id), nullable=False)


class CountDuplicate(Base):
    __tablename__ = "include_count_duplicates"
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey(CountChild.id), nullable=False)


class CustomCountQuery(Query):
    def count(self) -> int:
        return super().count() + 100


class CustomLimitQuery(Query):
    def limit(self, limit: Any) -> Any:
        return super().limit(1)


@pytest.fixture
def count_database():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        connection.execute(CountParent.__table__.insert(), [{"id": 1}])
        connection.execute(CountChild.__table__.insert(), [
            {"id": index, "parent_id": 1} for index in range(1, 7)
        ])
        connection.execute(CountDuplicate.__table__.insert(), [
            {"id": index, "child_id": (index + 1) // 2} for index in range(1, 13)
        ])
    try:
        yield engine
    finally:
        engine.dispose()


def read_include(
    engine, *, limit=3, threshold=3, query_class=Query,
    request_context=True, default_limit=3, enabled=True, registry=None,
):
    """Count only SQL emitted by the actual include operation, after root load."""
    app = Flask(__name__)
    app.request_class = SAFRSRequest
    app.config.update(
        ENABLE_RELATIONSHIPS=enabled, BIG_QUERY_THRESHOLD=threshold,
        DEFAULT_PAGE_LIMIT=default_limit,
    )
    statements: list[str] = []

    def capture(_connection, _cursor, statement, _parameters, _context, _many):
        statements.append(statement)

    with sessionmaker(bind=engine, query_cls=query_class)() as session:
        parent = session.get(CountParent, 1)
        event.listen(engine, "before_cursor_execute", capture)
        try:
            def execute():
                with ExitStack() as stack:
                    stack.enter_context(
                        app.test_request_context(f"/?page[children][limit]={limit}")
                        if request_context else app.app_context()
                    )
                    stack.enter_context(bind_db(SimpleNamespace(session=session, Model=Base)))
                    if registry is not None:
                        token = set_jsonapi_context(JsonApiContext(
                            query_params={"page[children][limit]": str(limit)},
                            authorization_registry=registry,
                            authorization_context=AuthContext("count-test", ("reader",)),
                        ))
                        stack.callback(reset_jsonapi_context, token)
                    g.ja_included = set()
                    data, metadata = parent._s_related_collection_data("children", [])
                    return [item.instance.id for item in data], metadata

            # The integration harness keeps an ambient Flask request open.
            # A programmatic read must genuinely have no request context.
            identifiers, metadata = execute() if request_context else Context().run(execute)
        finally:
            event.remove(engine, "before_cursor_execute", capture)
    return identifiers, metadata, sum("count(" in sql.lower() for sql in statements)


@pytest.mark.parametrize("size", [0, 2, 3, 6])
@pytest.mark.parametrize("threshold", [0, 2, 3, 4])
def test_standard_dynamic_include_reuses_total_and_preserves_warning(
    count_database, size, threshold
):
    with count_database.begin() as connection:
        connection.execute(CountChild.__table__.delete().where(CountChild.id > size))
    identifiers, metadata, counts = read_include(count_database, threshold=threshold)
    assert identifiers == list(range(1, min(size, 3) + 1))
    assert metadata["count"] == metadata["total"] == size
    assert metadata["limit"] == 3
    assert ("warning" in metadata) == (min(size, 3) >= threshold)
    assert counts == 1


def test_joined_sql_rows_are_not_confused_with_unique_orm_instances(
    count_database, monkeypatch
):
    monkeypatch.setattr(CountChild, "_s_query_scope", classmethod(
        lambda cls, query: query.join(CountDuplicate)
    ))
    identifiers, metadata, counts = read_include(count_database)
    assert identifiers == [1, 2]  # Three joined rows, two distinct ORM objects.
    assert metadata["total"] == 12
    assert "warning" in metadata  # Limited SQL COUNT is 3, not len(objects)==2.
    assert counts == 1


def test_query_scope_filters_totals_and_included_rows(count_database, monkeypatch):
    monkeypatch.setattr(CountChild, "_s_query_scope", classmethod(
        lambda cls, query: query.filter(CountChild.id <= 2)
    ))
    identifiers, metadata, counts = read_include(count_database)
    assert identifiers == [1, 2]
    assert metadata["total"] == 2
    assert "warning" not in metadata
    assert counts == 1


def test_existing_scope_limit_keeps_original_replaced_limit_count(
    count_database, monkeypatch
):
    monkeypatch.setattr(CountChild, "_s_query_scope", classmethod(
        lambda cls, query: query.limit(1)
    ))
    identifiers, metadata, counts = read_include(count_database)
    assert identifiers == [1, 2, 3]
    assert metadata["total"] == 1
    assert "warning" in metadata  # Replacing LIMIT 1 with LIMIT 3 counts 3.
    assert counts == 2


def test_custom_count_hook_keeps_limited_count(count_database):
    identifiers, metadata, counts = read_include(
        count_database, query_class=CustomCountQuery, threshold=50
    )
    assert identifiers == [1, 2, 3]
    assert metadata["total"] == 106
    assert "warning" in metadata  # Custom limited COUNT returns 103.
    assert counts == 2


def test_custom_limit_hook_keeps_limited_count(count_database, monkeypatch):
    # Turn the AppenderQuery into the Session's custom Query before LIMIT.
    monkeypatch.setattr(CountChild, "_s_query_scope", classmethod(
        lambda cls, query: query.filter(CountChild.id >= 1)
    ))
    identifiers, metadata, counts = read_include(
        count_database, query_class=CustomLimitQuery
    )
    assert identifiers == [1]
    assert metadata["total"] == 6
    assert "warning" not in metadata
    assert counts == 2


@pytest.mark.parametrize("limit, expected, counts", [(0, [], 1), (-1, list(range(1, 7)), 2)])
def test_zero_and_negative_flask_limits_keep_existing_semantics(
    count_database, limit, expected, counts
):
    identifiers, metadata, actual_counts = read_include(count_database, limit=limit)
    assert identifiers == expected
    assert metadata["total"] == 6
    assert metadata["limit"] == limit
    assert ("warning" in metadata) == (len(expected) >= 3)
    assert actual_counts == counts


@pytest.mark.parametrize("default_limit, expected_limit", [("2", 2), ("invalid", 250)])
def test_programmatic_include_uses_default_limit_and_invalid_value_fallback(
    count_database, default_limit, expected_limit
):
    with Flask("ambient-request").test_request_context("/"):
        identifiers, metadata, counts = read_include(
            count_database, request_context=False, default_limit=default_limit
        )
    assert identifiers == list(range(1, min(6, expected_limit) + 1))
    assert metadata["limit"] == expected_limit
    assert metadata["total"] == 6
    assert counts == 1


def test_disabled_relationships_do_not_execute_include_queries(count_database):
    identifiers, metadata, counts = read_include(count_database, enabled=False)
    assert identifiers == []
    assert metadata == {"warning": "ENABLE_RELATIONSHIPS set to false in config.py"}
    assert counts == 0


def test_empty_materialized_scope_does_not_execute_include_queries(
    count_database, monkeypatch
):
    monkeypatch.setattr(CountChild, "_s_query_scope", classmethod(lambda cls, query: []))
    identifiers, metadata, counts = read_include(count_database)
    assert identifiers == []
    assert metadata == {}
    assert counts == 0


def test_registered_target_uses_authorized_total_before_reusing_count(count_database):
    registry = AuthorizationRegistry(metadata=Base.metadata)
    registry.register(CountChild, key="count.child")
    registry.freeze()
    Base.metadata.create_all(count_database)
    with sessionmaker(bind=count_database)() as session:
        for identifier in (1, 2):
            registry.grant(
                session, scope_key="count-test", subject_key="reader",
                Model=CountChild, action="read", object_id=identifier,
            )
        session.commit()
    identifiers, metadata, counts = read_include(count_database, registry=registry)
    assert identifiers == [1, 2]
    assert metadata["count"] == metadata["total"] == 2
    assert "warning" not in metadata
    assert counts == 1
