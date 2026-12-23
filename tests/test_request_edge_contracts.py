"""Deterministic tests for request parsing and request-local state."""
from contextvars import copy_context
from types import SimpleNamespace

import pytest
from flask import Flask, request
from sqlalchemy import JSON, Column, Integer
from sqlalchemy.orm import Session

from safrs import SAFRSBase, tx
from safrs.base import Included, run_instance_access_check
from safrs.errors import ValidationError
from safrs.filtering import (
    coerce_filter_values, materialize_for_authorization, parse_filter_json,
)
from safrs.jsonapi_filters import _get_bracket_filters, _get_filter_arg, _included_paths
from safrs.request import SAFRSRequest, validate_json_payload
from safrs.rpc import parse_rpc_args


def test_nested_sessions_expire_without_falling_back_to_outer_request():
    with pytest.raises(TypeError):
        with tx._bind_session(None):
            pytest.fail("A missing session must be rejected")
    with Session() as outer, Session() as inner, tx._bind_session(outer):
        outer.info["_safrs_uow_active"] = True
        tx.note_write(object)
        assert tx.should_autocommit()
        with tx._bind_session(inner):
            assert not tx.has_writes()
            assert not tx.should_autocommit()
            tx.disable_autocommit()
            assert inner.info == {}
            inner.info["_safrs_uow_active"] = True
            tx.note_write(object)
            tx.disable_autocommit()
            assert tx.has_writes() and not tx.should_autocommit()
            snapshot = copy_context()
        assert tx.current_session() is outer
        assert tx.should_autocommit()
        with pytest.raises(RuntimeError, match="expired"):
            snapshot.run(tx.current_session)
        assert not snapshot.run(tx.in_request)
        assert not snapshot.run(tx.should_autocommit)


def test_request_autocommit_opt_out_survives_nested_request():
    token = tx.begin_request()
    try:
        tx.note_write(object)
        tx.disable_autocommit()
        tx.disable_autocommit()
        nested = tx.begin_request()
        try:
            assert not tx.has_writes()
            tx.note_write(object)
            assert tx.should_autocommit()
        finally:
            tx.end_request(nested)
        assert tx.has_writes() and not tx.should_autocommit()
    finally:
        tx.end_request(token)


@pytest.mark.parametrize("valid,payload", [(True, None), (False, None), (True, {"meta": {"args": None}})])
def test_empty_rpc_body_never_forwards_query_arguments(valid, payload):
    args = parse_rpc_args(http_method="post", valid_jsonapi=valid, query_items=[("x", 1)], payload=payload)
    assert args == {}


@pytest.mark.parametrize("valid,payload", [(False, []), (True, []), (True, {"meta": {"args": []}})])
def test_invalid_rpc_container_is_rejected(valid, payload):
    with pytest.raises(ValidationError):
        parse_rpc_args(http_method="POST", valid_jsonapi=valid, query_items=[], payload=payload)


def test_flask_payload_boundaries_and_preflight():
    app = Flask(__name__)
    app.request_class = SAFRSRequest
    app.config.update(MAX_REQUEST_RESOURCES=2, MAX_JSON_DEPTH=8)
    with app.test_request_context("/", method="OPTIONS"):
        assert request.get_jsonapi_payload() is None
    with app.test_request_context("/", method="POST", json=[]):
        with pytest.raises(ValidationError):
            request.get_jsonapi_payload()
    with app.app_context():
        row = {"type": "item", "id": "0"}
        validate_json_payload({"data": [row], "included": [row]})
        with pytest.raises(ValidationError):
            validate_json_payload({"data": [row], "included": [row, row]})


def test_plain_flask_request_filter_fallback_and_limits():
    app = Flask(__name__)
    app.config.update(MAX_FILTER_LENGTH=60, MAX_FILTER_CLAUSES=1, MAX_FILTER_VALUES=2,
                      MAX_INCLUDE_DEPTH=1, MAX_INCLUDE_PATHS=1)
    with app.test_request_context("/?filter=active&filter[name]=Ada&sort=id"):
        assert _get_filter_arg() == "active"
        assert _get_bracket_filters() == {"name": "Ada"}
        request.filter_validation_error = "Validation Error: malformed"
        with pytest.raises(ValidationError):
            _get_bracket_filters()
        assert coerce_filter_values(Column(JSON), "a,b", "x") == ["a", "b"]
        for invalid in ("x" * 61, '[{"name":"a"},{"name":"b"}]', '[1,2,3]'):
            with pytest.raises(ValidationError):
                parse_filter_json(invalid)
        with pytest.raises(ValidationError):
            coerce_filter_values(Column(Integer), "1,2,3", "x")
        with pytest.raises(ValidationError):
            _included_paths(object, "a.b")
        with pytest.raises(ValidationError):
            _included_paths(SimpleNamespace(_s_relationships={"one": 1, "two": 2}), "+all")
    row = object()
    assert materialize_for_authorization(row) == [row]
    assert materialize_for_authorization(None) == []


def test_relationship_pagination_offset_and_size_are_independent():
    req = SAFRSRequest.from_values(query_string={
        "page[number]": "2", "page[size]": "5", "page[books][offset]": "0", "page[books][limit]": "7",
    })
    assert (req.page_offset, req.page_limit) == (5, 5)
    assert (req.get_page_offset("books"), req.get_page_limit("books")) == (0, 7)


def test_relationship_number_and_size_override_parent_pagination():
    req = SAFRSRequest.from_values(query_string={
        "page[number]": "2", "page[size]": "5", "page[books][number]": "3", "page[books][size]": "7",
    })
    actual = req.get_page_offset("books"), req.get_page_limit("books")
    assert actual == (14, 7)
    assert (req.page_offset, req.page_limit) == (5, 5)
    assert (req.get_page_offset("authors"), req.get_page_limit("authors")) == (0, 5)


@pytest.mark.parametrize("params,expected", [
    ({"number": "3"}, (0, 5)),
    ({"size": "7"}, (0, 5)),
    ({"number": "bad", "size": "7"}, (0, 5)),
    ({"number": "3", "size": "bad"}, (0, 5)),
    ({"number": "0", "size": "7"}, (0, 5)),
    ({"number": "3", "size": "-1"}, (0, 5)),
    ({"number": "1", "size": "7"}, (0, 7)),
    ({"number": "3", "size": "7", "offset": "0", "limit": "4"}, (0, 4)),
])
def test_relationship_page_fallback_and_explicit_values(params, expected):
    query = {"page[limit]": "5"}
    query.update({f"page[books][{key}]": value for key, value in params.items()})
    req = SAFRSRequest.from_values(query_string=query)
    assert (req.get_page_offset("books"), req.get_page_limit("books")) == expected


def test_successful_write_checks_run_once_per_row_and_action():
    seen = []

    def authorize(view):
        def wrapped(**kwargs):
            seen.append((view.__name__, kwargs))
            return view(**kwargs)
        return wrapped

    class Row:
        _s_object_id = "row_id"
        jsonapi_id = "7"
        decorators = [authorize]
        custom_decorators = [authorize]

    row = Row()
    with Flask(__name__).test_request_context():
        for action in ("link", "link", "unlink", "cascade_delete"):
            assert run_instance_access_check(Row, row, action)
        assert seen == [(op, {"row_id": "7"}) for op in ("patch", "patch", "delete")]
        assert run_instance_access_check(Row, None)
        assert Included.encode() == []
    assert Included.encode() == []


def test_model_serialization_with_and_without_flask_context():
    from flask import g

    class Item(SAFRSBase):
        _s_type = "records"
        _s_object_id = "record_id"
        _s_relationships = {}
        jsonapi_id = "0"
        __safrs_config__ = {"url_root": "https://example.org/", "hooks": {"label": str.upper}}

        def to_dict(self):
            return {"title": "book"}

        def _s_get_related(self):
            return {}

    row = object.__new__(Item)
    assert Item._s_url == ""
    assert row._s_get_hook("label")("a") == "A"
    assert row._s_get_include_settings()[1] == set()
    app = Flask(__name__)
    with app.app_context():
        app.add_url_rule("/items/", Item.get_endpoint(), lambda: "")
        app.add_url_rule("/items/<record_id>/", Item.get_endpoint(type="instance"), lambda record_id: "")
    with app.test_request_context("/?include=owner.books&exclude=secret"):
        g.ja_data = set()
        assert Item._s_url == "https://example.org/items/"
        assert row._s_get_include_settings() == (["owner.books"], {"owner"}, ["secret"])
        doc = row._s_jsonapi_encode()
        assert doc["links"]["self"] == "https://example.org/items/0/"
        assert doc["attributes"] == {"title": "book"}
        assert row in g.ja_data
        app.config.update(MAX_INCLUDE_PATHS=1, MAX_INCLUDE_DEPTH=1)
        with pytest.raises(ValidationError):
            row._s_get_include_settings()
        row.included_list = ["a", "b"]
        with pytest.raises(ValidationError):
            row._s_get_include_settings()


def test_registered_filter_read_sets_include_custom_and_builtin_fields():
    from sqlalchemy import String
    from sqlalchemy.orm import declarative_base
    from safrs import AuthorizationRegistry, jsonapi_filter_fields
    from safrs.authorization import current_query_fields
    from safrs.jsonapi_context import (
        JsonApiContext, get_jsonapi_context, reset_jsonapi_context, set_jsonapi_context,
    )

    base = declarative_base()

    class Standard(SAFRSBase, base):
        __tablename__ = "request_standard"
        id = Column(Integer, primary_key=True)
        title = Column(String)
        rank = Column(Integer)

    class Custom(SAFRSBase, base):
        __tablename__ = "request_custom"
        id = Column(Integer, primary_key=True)
        title = Column(String)
        rank = Column(Integer)

        @classmethod
        @jsonapi_filter_fields("rank")
        def filter(cls, value):
            pytest.fail("Collecting field names must not execute a custom filter")

    registry = AuthorizationRegistry(metadata=base.metadata)
    registry.register(Standard, key="standard")
    registry.register(Custom, key="custom")
    query = {"filter": '{"name":"rank","op":"eq","val":1}', "sort": "-title,rank,id"}
    token = set_jsonapi_context(JsonApiContext(query_params=query, authorization_registry=registry))
    try:
        for model in (Custom, Standard):
            assert current_query_fields(model) == ("rank", "title")
        query["sort"] = "missing"
        with pytest.raises(ValidationError):
            current_query_fields(Standard)
    finally:
        reset_jsonapi_context(token)
    with pytest.raises(RuntimeError, match="not set"):
        get_jsonapi_context()


def test_registered_foreign_key_and_relationship_changes_are_blocked_before_mutation():
    from sqlalchemy import ForeignKey, String
    from sqlalchemy.orm import declarative_base, relationship
    from safrs import AuthContext, AuthorizationRegistry
    from safrs.authorization import reject_current_relationship_fields
    from safrs.errors import UnAuthorizedError
    from safrs.jsonapi_context import JsonApiContext, reset_jsonapi_context, set_jsonapi_context

    base = declarative_base()

    class Team(base):
        __tablename__ = "request_teams"
        id = Column(String, primary_key=True)

    class Member(base):
        __tablename__ = "request_members"
        id = Column(Integer, primary_key=True)
        team_id = Column(ForeignKey(Team.id))
        team = relationship(Team, backref="members")

    registry = AuthorizationRegistry(metadata=base.metadata)
    registry.register(Team, key="team")
    registry.register(Member, key="member")
    context = AuthContext("site", ("user",))
    token = set_jsonapi_context(JsonApiContext(query_params={}, authorization_registry=registry))
    try:
        team = Team(id="first")
        member = Member(id=1, team=team)
        with pytest.raises(UnAuthorizedError):
            reject_current_relationship_fields(Member, ["team"])
        with pytest.raises(UnAuthorizedError):
            registry.require_create(None, context, Member, fields=["team_id"])
        with pytest.raises(UnAuthorizedError):
            registry.ensure_delete_supported(team)
        assert member.team is team
        assert team.members == [member]
        with pytest.raises(ValidationError):
            registry.object_key(Team, Team(id=None))
    finally:
        reset_jsonapi_context(token)


@pytest.mark.parametrize("query,expected", [
    ({"page[number]": "bad", "page[size]": "2"}, [0, 2]),
    ({"page[number]": "0", "page[size]": "2"}, [0, 2]),
    ({"page[number]": "-2", "page[size]": "2"}, [0, 2]),
    ({"page[number]": "3", "page[size]": "0"}, [0, 5]),
    ({"page[number]": "3", "page[size]": "-2", "page[limit]": "4"}, [0, 4]),
    ({"page[number]": "2", "page[size]": "bad"}, [0, 5]),
    ({"page[number]": "2", "page[size]": "", "page[limit]": "3"}, [0, 3]),
    ({"page[number]": "", "page[size]": "2", "page[offset]": "7"}, [7, 2]),
    ({"page[number]": "3", "page[size]": "2", "page[limit]": "4"}, [4, 2]),
    ({"page[number]": "3", "page[size]": "2", "page[offset]": "7"}, [7, 2]),
    ({"page[number]": "3", "page[size]": "2", "page[offset]": "0"}, [4, 2]),
])
def test_relationship_pagination_flask_legacy_http(query, expected):
    # Exercise Flask extensions which read request properties outside JsonApiContext.
    app = Flask(__name__)
    app.request_class = SAFRSRequest
    app.config.update(DEFAULT_PAGE_LIMIT=5, PROPAGATE_EXCEPTIONS=False)

    @app.get("/legacy")
    def legacy():
        return {"page": [request.page_offset, request.page_limit],
                "child_limit": request.get_page_limit("children")}

    response = app.test_client().get("/legacy", query_string=query)
    assert response.status_code == 200
    assert response.get_json() == {"page": expected, "child_limit": expected[1]}
