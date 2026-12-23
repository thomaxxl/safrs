from __future__ import annotations

from copy import deepcopy
import json
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

import safrs
from fastapi import APIRouter, FastAPI, Request

from safrs.fastapi.api import SafrsFastAPI


class _SourceModel:
    _s_type = "Order"
    _s_collection_name = "Order"
    _s_jsonapi_attrs = {"Id": object(), "ShipName": object()}


class _EncodedResource:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def _s_jsonapi_encode(self) -> dict[str, Any]:
        return deepcopy(self._payload)


def _request(path: str, query: str) -> Request:
    return Request(
        {
            "type": "http",
            "method": "GET",
            "path": path,
            "headers": [],
            "query_string": query.encode(),
        }
    )


def test_encode_resource_includes_links_and_relationships() -> None:
    api = SafrsFastAPI(FastAPI(), prefix="/api")

    encoded = {
        "type": "Order",
        "id": "10248",
        "attributes": {"Id": 10248, "ShipName": "Ship Name"},
        "links": {"self": "/api/Order/10248/"},
        "relationships": {
            "Customer": {"links": {"self": "/api/Order/10248/Customer"}, "data": {"type": "Customer", "id": "VINET"}},
            "Location": {"links": {"self": "/api/Order/10248/Location"}, "data": None},
            "OrderList": {"links": {"self": "/api/Order/10248/OrderList"}, "data": []},
        },
    }
    obj = _EncodedResource(encoded)

    payload = api._encode_resource(_SourceModel, obj, include_relationships=True, include_links=True)

    assert payload["links"]["self"] == "/api/Order/10248/"
    assert payload["relationships"]["Customer"]["links"]["self"] == "/api/Order/10248/Customer"
    assert payload["relationships"]["Customer"]["data"] == {"type": "Customer", "id": "VINET"}
    assert payload["relationships"]["Location"]["data"] is None
    assert payload["relationships"]["OrderList"]["data"] == []

    payload_no_links = api._encode_resource(_SourceModel, obj, include_relationships=True, include_links=False)
    assert "links" not in payload_no_links
    assert "relationships" in payload_no_links

    payload_no_rels = api._encode_resource(_SourceModel, obj, include_relationships=False, include_links=True)
    assert "links" in payload_no_rels
    assert "relationships" not in payload_no_rels

    payload_sparse = api._encode_resource(
        _SourceModel,
        _EncodedResource(
            {
                "type": "Order",
                "id": "10248",
                "attributes": {"Id": 10248, "ShipName": "Ship Name"},
                "links": {"self": "/api/Order/10248/"},
                "relationships": {},
            }
        ),
        wanted_fields={"Id"},
    )
    assert payload_sparse["attributes"] == {"Id": 10248}


def test_pagination_links_stop_at_last_nonempty_page() -> None:
    api = SafrsFastAPI(FastAPI(), prefix="/api")
    request = _request(
        "/api/Order/",
        "include=Customer,Employee&page[offset]=0&page[limit]=1",
    )

    links = api._pagination_links(request, count=830, page_offset=0, limit=1)

    assert links["self"] == "/api/Order/?include=Customer,Employee&page[offset]=0&page[limit]=1"
    assert links["next"] == "/api/Order/?include=Customer,Employee&page[offset]=1&page[limit]=1"
    assert links["last"] == "/api/Order/?include=Customer,Employee&page[offset]=829&page[limit]=1"
    assert "first" not in links
    assert "prev" not in links


def test_pagination_links_edge_counts_preserve_query_and_drop_stale_paging() -> None:
    api = SafrsFastAPI(FastAPI(), prefix="/api")
    preserved = {
        "sort": "ShipName,-Id",
        "filter": '[{"name": "ShipName", "op": "eq", "value": "VINET"}]',
        "fields[Order]": "Id,ShipName",
        "include": "Customer,Employee",
    }
    stale = {"page[number]": "3", "page[size]": "7"}
    request = _request("/api/Order/", urlencode({**preserved, **stale}))

    def _check(link: str, expected_offset: str) -> None:
        split = urlsplit(link)
        assert split.path == "/api/Order/"
        parts = parse_qs(split.query, keep_blank_values=True)
        for key, value in preserved.items():
            assert parts.get(key) == [value]
        for key in stale:
            assert key not in parts
        assert parts["page[offset]"] == [expected_offset]
        assert parts["page[limit]"] == ["2"]

    for count in (0, 1, 5, 6):
        offset_links = api._pagination_links(request, count=count, page_offset=0, limit=2)
        last_offset = max(count - 1, 0) // 2 * 2
        expected_keys = {"self", "next", "last"} if count > 2 else {"self"}
        assert set(offset_links) == expected_keys
        _check(offset_links["self"], "0")
        if "next" in offset_links:
            _check(offset_links["next"], "2")
        if "last" in offset_links:
            _check(offset_links["last"], str(last_offset))

        last_links = api._pagination_links(request, count=count, page_offset=last_offset, limit=2)
        expected_last_keys = {"self", "first", "prev"} if last_offset > 0 else {"self"}
        assert set(last_links) == expected_last_keys
        _check(last_links["self"], str(last_offset))
        if "first" in last_links:
            _check(last_links["first"], "0")
        if "prev" in last_links:
            _check(last_links["prev"], str(last_offset - 2))


def test_jsonapi_data_response_uses_shared_formatter() -> None:
    api = SafrsFastAPI(FastAPI(), prefix="/api")
    response = api._jsonapi_data_response(data=[], count=0)
    payload = json.loads(response.body.decode("utf-8"))

    assert payload["jsonapi"] == {"version": "1.0"}
    assert payload["data"] == []
    assert payload["included"] == []
    assert payload["meta"]["count"] == 0


def test_add_route_with_slash_parity_logs_exposed_route(monkeypatch: Any) -> None:
    api = SafrsFastAPI(FastAPI(), prefix="/api")
    router = APIRouter(prefix="/api")
    messages: list[str] = []

    def _capture_info(message: str, *args: Any, **_kwargs: Any) -> None:
        rendered = message % args if args else message
        messages.append(str(rendered))

    monkeypatch.setattr(safrs.log, "info", _capture_info)

    def _endpoint() -> dict[str, Any]:
        return {"ok": True}

    api._add_route_with_slash_parity(
        router=router,
        path="/Order",
        endpoint=_endpoint,
        methods=["GET"],
        summary="List Order",
        dependencies=[],
        operation_id="get_Order_collection",
    )

    assert any("Exposing GET on /api/Order" in message for message in messages)
