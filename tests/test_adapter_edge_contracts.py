"""Adapter boundary conditions that do not need a running HTTP server."""
from copy import deepcopy
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship
from starlette.exceptions import HTTPException
from starlette.requests import Request

from safrs import SAFRSBase
from safrs.errors import ValidationError
from safrs.fastapi.api import (
    JSONAPIHTTPError, SafrsFastAPI, _json_pointer_from_loc, _jsonapi_validation_errors,
)


@pytest.fixture
def api():
    return SafrsFastAPI(FastAPI())


def test_error_locations_preserve_indexes_escape_segments_and_omit_input():
    locations = [
        ["body", "items", 0, "a/b~c"], ("query", "filter[name]"), ("header", "x-role"),
        ("body",), None, (), ("path", "id"),
    ]
    exc = RequestValidationError([{"loc": loc, "input": "not for clients"} for loc in locations])
    errors = _jsonapi_validation_errors(exc)
    assert len(errors) == len(locations)
    assert all(item["status"] == "422" and "input" not in item for item in errors)
    assert errors[0]["source"] == {"pointer": "/items/0/a~1b~0c"}
    assert errors[1]["source"] == {"parameter": "filter[name]"}
    assert errors[2]["meta"] == {"location": ["header", "x-role"]}
    assert errors[-1]["meta"] == {"location": ["path", "id"]}
    for item in errors[3:6]:
        assert "source" not in item and "meta" not in item
    assert _json_pointer_from_loc(()) is None
    assert _json_pointer_from_loc(("query", "name")) is None
    assert _jsonapi_validation_errors(RequestValidationError([])) == [
        {"status": "422", "title": "Validation Error", "detail": "Request validation failed"}
    ]


def test_response_overrides_keep_other_media_and_do_not_mutate_source():
    original = {200: {"description": "old", "content": {"json": {"a": 1}, "csv": {}}}, 403: {}}
    update = {200: {"description": "new", "content": {"json": {"b": 2}}}, 403: {"description": "denied"}}
    snapshot = deepcopy((original, update))
    result = SafrsFastAPI._merge_response_docs(None, original, {}, update)
    assert result == {
        200: {"description": "new", "content": {"json": {"b": 2}, "csv": {}}},
        403: {"description": "denied"},
    }
    assert (original, update) == snapshot
    assert SafrsFastAPI._merge_response_docs(None, {}) is None


def test_tag_metadata_preserves_application_descriptions(api):
    class Book:
        """Books available for checkout."""

    api.app.openapi_tags = [None, {}, {"name": "a"}, {"name": "b", "description": "custom"}, {"name": "a"}]
    for name in ("a", "b", "c"):
        api._ensure_tag_metadata(Book, name)
    tags = api.app.openapi_tags
    assert [tag["name"] for tag in tags] == ["a", "b", "c"]
    assert tags[0]["description"]
    assert tags[1]["description"] == "custom"


@pytest.mark.parametrize("schema", [{"components": None}, {"components": {"schemas": []}}])
def test_openapi_patch_is_idempotent_and_preserves_nonstandard_components(schema):
    app = FastAPI()
    app.openapi = lambda: deepcopy(schema)
    api = SafrsFastAPI(app)
    patched = app.openapi
    api._install_openapi_schema_patch()
    assert app.openapi is patched
    assert app.openapi() == schema


@pytest.mark.parametrize("mode", ["legacy", "strict"])
def test_sparse_fields_and_sort_token_boundaries(mode):
    api = SafrsFastAPI(FastAPI(), jsonapi_mode=mode)
    request = Request({"type": "http", "query_string": b"fields[Book]=a,b,,a&fields[User]=&other=z"})
    expected = {"Book": {"a", "b"}}
    if mode == "strict":
        expected["User"] = set()
    assert api._parse_sparse_fields_map(request) == expected
    assert api._parse_sort_terms(" , -, ") == [("id", False)]
    assert api._parse_sort_terms(" name, -title,,id") == [("name", False), ("title", True), ("id", False)]


@pytest.mark.parametrize("error", [RuntimeError, ValidationError])
def test_id_validation_errors_are_client_errors(api, error):
    def reject(raw):
        raise error("internal detail")

    assert api._normalize_jsonapi_id(object, "001") == "001"
    model = SimpleNamespace(id_type=SimpleNamespace(validate_id=reject))
    with pytest.raises(JSONAPIHTTPError) as caught:
        api._normalize_jsonapi_id(model, "invalid")
    assert caught.value.status_code == 400
    assert caught.value.payload["errors"][0]["status"] == "400"
    if error is RuntimeError:
        assert "internal detail" not in str(caught.value.payload)


def test_rpc_result_cycles_and_repeated_identifiers_do_not_hide_unknown_types(api):
    class Row:
        pass

    api._models_by_resource_type["rows"] = Row
    link = {"type": "rows", "id": "1"}
    result = {"data": [link, dict(link)]}
    result["self"] = result
    result["data"].append(result["data"])
    assert api._rpc_result_resources(result) == [(Row, "1")]
    result["included"] = [{"type": "unknown", "id": "1"}]
    with pytest.raises(HTTPException) as caught:
        api._rpc_result_resources(result)
    assert caught.value.status_code == 403


def test_created_resources_share_one_included_author_and_sparse_linkage(api):
    base = declarative_base()

    class Writer(SAFRSBase, base):
        __tablename__ = "adapter_writer"
        id = Column(Integer, primary_key=True)
        name = Column(String)
        bio = Column(String)

    class Novel(SAFRSBase, base):
        __tablename__ = "adapter_novel"
        id = Column(Integer, primary_key=True)
        writer_id = Column(ForeignKey(Writer.id))
        writer = relationship(Writer)

    writer = Writer(id=1, name="Ada", bio="full")
    books = [Novel(id=i, writer=writer) for i in [2, 3]]
    for book in books:
        links = api._encode_relationships(Novel, book, include_relationship_names=set())
        assert links["writer"]["data"] is None
        assert api._encode_relationships(Novel, book)["writer"]["data"] == {"type": Writer._s_type, "id": "1"}
    included = api._collect_included_for_created(Novel, books, [["writer"]], {Writer._s_type: {"name"}})
    assert len(included) == 1
    assert included[0]["id"] == "1"
    assert included[0]["attributes"] == {"name": "Ada"}


def test_unknown_http_status_and_structured_detail_are_representable():
    from safrs.fastapi.api import _jsonapi_http_exception_payload

    doc = _jsonapi_http_exception_payload(HTTPException(499, detail={"reason": "cancelled"}))
    assert doc["errors"][0]["status"] == "499"
    assert doc["errors"][0]["title"] == "HTTP Error"
    assert "cancelled" in doc["errors"][0]["detail"]


def test_partial_authorization_configuration_is_rejected():
    from safrs import AuthorizationRegistry

    for settings in ({"authorization": AuthorizationRegistry()}, {"principal_dependency": lambda: None}):
        with pytest.raises(ValueError, match="configured together"):
            SafrsFastAPI(FastAPI(), **settings)
