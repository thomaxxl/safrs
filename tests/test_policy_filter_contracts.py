"""Field visibility, typed filters and RPC exposure contracts."""
import datetime as dt
from types import SimpleNamespace
from typing import Optional

import pytest
from fastapi import FastAPI
from flask import Flask
from sqlalchemy import Boolean, Column, Date, DateTime, Time

from safrs import jsonapi_rpc
from safrs.errors import UnAuthorizedError, ValidationError
from safrs.fastapi.api import SafrsFastAPI
from safrs.filtering import (
    apply_filter_read_permissions, coerce_filter_values, custom_filter_read_fields,
    get_filterable_attribute, jsonapi_filter_fields, require_filterable_attribute,
)
from safrs.jsonapi import SAFRSJSONRPCAPI
from safrs.jsonapi_filters import get_swagger_filters


def test_filter_metadata_agrees_with_custom_filter_permissions():
    class Entry:
        _s_class_name = "Entry"
        code = Column(Boolean)
        private = Column(Boolean)
        private.filterable = False
        code.description = "Active flag"
        _s_jsonapi_attrs = {"code": code, "private": private}
        _s_column_dict = _s_jsonapi_attrs

    class Endpoint:
        SAFRSObject = Entry
        filters = get_swagger_filters

    params = {item["name"]: item for item in Endpoint.filters()}
    assert "filter[private]" not in params
    assert params["filter[code]"]["description"] == "Active flag"
    assert require_filterable_attribute(Entry, "code") is Entry.code
    for name in ("private", "owner.code", "", "missing"):
        with pytest.raises(ValidationError):
            require_filterable_attribute(Entry, name)
        with pytest.raises(ValidationError):
            custom_filter_read_fields(Entry, jsonapi_filter_fields("code", name)(lambda: None))
    with pytest.raises(ValidationError):
        custom_filter_read_fields(Entry, lambda: None)
    assert custom_filter_read_fields(Entry, jsonapi_filter_fields("code")(lambda: None)) == ("code",)
    Entry.id_type = SimpleNamespace(primary_keys=["code"])
    assert get_filterable_attribute(Entry, "id") is Entry.code
    Entry.id_type.primary_keys.append("other")
    assert get_filterable_attribute(Entry, "id") is None


def test_filter_permission_failure_removes_only_unreadable_rows():
    class Row:
        def __init__(self, permission):
            self.permission = permission

        def _s_check_perm(self, name, mode):
            if self.permission is None:
                raise RuntimeError("no decision")
            return mode == "r" and (name == "title" or self.permission)

    allowed = Row(True)
    rows = [Row(False), object(), Row(None), allowed]
    assert apply_filter_read_permissions(Row, rows, ["id", "title", "owner", "title"]) == [allowed]


@pytest.mark.parametrize(("column", "value", "expected"), [
    (Boolean, "on, OFF, yes,0", [True, False, True, False]),
    (Date, "2024-02-29", [dt.date(2024, 2, 29)]),
    (Time, "23:59:59", [dt.time(23, 59, 59)]),
    (DateTime, "2024-02-29T00:00:00+00:00", [dt.datetime(2024, 2, 29, tzinfo=dt.timezone.utc)]),
])
def test_filter_values_are_all_validated_before_query(column, value, expected):
    attr = Column(column)
    assert coerce_filter_values(attr, value, "flag") == expected
    for suffix in [",", ",invalid"]:
        with pytest.raises(ValidationError):
            coerce_filter_values(attr, value + suffix, "flag")


def test_rpc_discovery_fallback_exposes_only_decorated_methods():
    class Parent:
        @classmethod
        @jsonapi_rpc(http_methods=["GET"])
        def lookup(cls):
            return "visible"

        def internal(self):
            return "private"

    class Service(Parent):
        @jsonapi_rpc(http_methods=["POST"])
        def publish(self):
            return "ok"

    api = SafrsFastAPI(FastAPI())
    assert sorted(api._discover_rpc_methods(Service)) == [
        ("lookup", True, ["GET"]), ("publish", False, ["POST"])
    ]


def test_rpc_signature_separates_optional_defaults_and_request_fields():
    def publish(self, count: int, ratio: float, flag: bool, labels: list[str], options: dict,
                date: dt.date, stamp: dt.datetime, time: dt.time, limit: Optional[int] = None, **kwargs):
        pass

    fields, required, params = SafrsFastAPI._rpc_signature_fields(publish)
    assert required == ["count", "ratio", "flag", "labels", "options", "date", "stamp", "time"]
    assert [param["name"] for param in params] == required + ["limit"]
    assert [fields[key]["type"] for key in required] == [
        "integer", "number", "boolean", "array", "object", "string", "string", "string"
    ]
    assert fields["date"]["format"] == "date"
    assert fields["stamp"]["format"] == "date-time"
    assert fields["limit"] == {"type": "integer", "default": None}


def test_fastapi_linkage_omits_unrequested_and_unavailable_identity():
    class Target:
        _s_type = "records"

        @property
        def jsonapi_id(self):
            raise ValueError("unavailable")

    api = SafrsFastAPI(FastAPI())
    rel = SimpleNamespace(uselist=False, mapper=SimpleNamespace(class_=Target))
    row = SimpleNamespace(jsonapi_id=0)
    assert api._relationship_data(rel, "owner", row, include_data=True) == {"type": "records", "id": "0"}
    assert api._relationship_data(rel, "owner", row, include_data=False) is None
    assert api._relationship_data(rel, "owner", None, include_data=True) is None
    assert api._relationship_data(rel, "owner", Target(), include_data=True) is None
    rel.uselist = True
    assert api._relationship_data(rel, "children", [row], include_data=True) == []


def test_cyclic_rpc_result_still_checks_later_nested_identifiers():
    app = Flask(__name__)
    checked = []

    class Target:
        _s_type = "records"
        _s_object_id = "record_id"
        jsonapi_id = "7"

        @classmethod
        def get_instance(cls, key):
            checked.append(key)
            return cls()

        def _s_check_instance_access(self, action):
            return False

    class Endpoint(SAFRSJSONRPCAPI):
        SAFRSObject = Target

    app.extensions["safrs_api"] = SimpleNamespace(_model_method_decorators={Target: []})
    result = []
    result.extend([result, {"included": ({"type": "records", "id": "7"},)}])
    with app.test_request_context(), pytest.raises(UnAuthorizedError):
        Endpoint()._authorize_rpc_resources(result)
    assert checked == ["7"]


@pytest.mark.parametrize(("length", "parts", "expected"), [
    (b"invalid", [b"a"], 413),
    (b"5", [b"12345"], 413),
    (None, [b"12", b"345"], 413),
    (None, [b"12", b"34"], 204),
    (b"4", [b"1234"], 204),
])
def test_request_size_boundary_for_buffered_and_streamed_input(length, parts, expected):
    import asyncio
    import json
    from safrs.fastapi.api import _RequestBodyLimitMiddleware

    sent, completed = [], []
    chunks = iter(parts)

    async def receive():
        return {"type": "http.request", "body": next(chunks)}

    async def send(message):
        sent.append(message)

    async def app(scope, receive, send):
        body = b"".join([(await receive())["body"] for _ in parts])
        completed.append(body)
        await send({"type": "http.response.start", "status": 204})
        await send({"type": "http.response.body", "body": b""})

    headers = [] if length is None else [(b"Content-Length", length)]
    middleware = _RequestBodyLimitMiddleware(app, max_bytes=4)
    asyncio.run(middleware({"type": "http", "headers": headers}, receive, send))
    assert [item["status"] for item in sent if item["type"] == "http.response.start"] == [expected]
    if expected == 413:
        assert completed == []
        assert json.loads(sent[-1]["body"])["errors"][0]["status"] == "413"
    else:
        assert completed == [b"1234"]


def test_relationship_visibility_modes_reject_unknown_configuration():
    from safrs.fastapi.api import RelationshipItemMode

    for mode in RelationshipItemMode:
        assert SafrsFastAPI._coerce_relationship_item_mode(" " + mode.value.upper()) is mode
    with pytest.raises(ValueError):
        SafrsFastAPI._coerce_relationship_item_mode("unknown")


def test_documentation_samples_never_call_dynamic_defaults():
    from safrs.safrs_types import _static_column_sample

    def forbidden():
        pytest.fail("Documentation evaluated a dynamic default")

    attr = Column(Boolean, default=forbidden)
    assert _static_column_sample(attr) is False
    assert _static_column_sample(Column(Boolean, default=True)) is True
    attr.sample = "explicit"
    assert _static_column_sample(attr) == "explicit"
    assert _static_column_sample(Column(Date)) == "0001-01-01"
    assert _static_column_sample(Column(DateTime)) == "0001-01-01 00:00:00"


def test_undocumented_rpc_default_belongs_to_trailing_argument():
    from safrs.swagger_doc import _populate_undocumented_method_fields

    class Reports:
        def export(self, title, limit=10):
            pass

    fields = {}
    _populate_undocumented_method_fields(
        Reports.export, Reports, "export", "post", ["self", "title", "limit"], fields,
    )
    args = fields["meta"]["properties"]["args"]["properties"]
    assert "limit" in args, args
    assert "example" not in args.get("title", {})
    assert args["limit"]["example"] == 10
    assert args["limit"]["type"] == "integer"


def test_undocumented_rpc_swagger_preserves_default_order():
    from safrs.swagger_doc import get_swagger_doc_arguments

    class Reports:
        @classmethod
        def export(cls, title, limit=10, archived=False):
            pass

        @staticmethod
        def preview(title):
            pass

    _, fields, _, _ = get_swagger_doc_arguments(Reports, "export", "post")
    assert fields["meta"]["properties"]["args"]["properties"] == {
        "limit": {"example": 10, "type": "integer"},
        "archived": {"example": False, "type": "boolean"},
    }
    _, fields, _, _ = get_swagger_doc_arguments(Reports, "preview", "post")
    assert "properties" not in fields["meta"]["properties"]["args"]
