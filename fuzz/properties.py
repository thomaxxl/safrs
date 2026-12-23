"""Standalone, bounded property tests. Run with ./run.sh fuzz in safrs-example."""
import json
from types import SimpleNamespace
from urllib.parse import unquote, urlsplit

from flask import Flask
from hypothesis import given, settings, strategies as st
from sqlalchemy import Column, Integer, String

from safrs.fastapi.api import _json_pointer_from_loc
from safrs.filtering import coerce_filter_values, filter_attribute_names
from safrs.jsonapi import _build_location_header
from safrs.rpc import parse_rpc_args
from safrs.safrs_types import SAFRSID

bounded = settings(max_examples=150, deadline=None, derandomize=True, database=None)
text = st.text(max_size=32)
integer = st.integers(min_value=-(2**31), max_value=2**31 - 1)


@bounded
@given(st.lists(st.one_of(text, integer), min_size=1, max_size=8))
def test_json_pointer_round_trip(parts):
    pointer = _json_pointer_from_loc(("body", *parts))
    assert pointer.startswith("/")
    decoded = [item.replace("~1", "/").replace("~0", "~") for item in pointer[1:].split("/")]
    assert decoded == list(map(str, parts))


@bounded
@given(st.lists(integer, min_size=1, max_size=15))
def test_csv_integer_filter_preserves_order_and_multiplicity(values):
    raw = ", ".join(map(str, values))
    assert coerce_filter_values(Column(Integer), raw, "number") == values


@bounded
@given(st.lists(st.sampled_from(["name", "city", "rank", "label"]), min_size=1, max_size=8), text)
def test_structured_filter_read_set_depends_on_names_not_values(names, value):
    terms = [{"name": name, "op": "eq", "val": value} for name in names]
    assert filter_attribute_names(json.dumps(terms)) == set(names)


@bounded
@given(text, st.dictionaries(text, text, max_size=5))
def test_rpc_transport_arguments_do_not_reach_get_handlers(field, body):
    params = [("sort", "id"), ("include", "owner"), ("page[limit]", "2"),
              (f"filter[{field}]", "hidden"), (f"fields[{field}]", "x"), ("arg", field)]
    assert parse_rpc_args(http_method="GET", valid_jsonapi=True, query_items=params,
                          payload={"meta": {"args": body}}) == {"arg": field}
    assert parse_rpc_args(http_method="POST", valid_jsonapi=True, query_items=params,
                          payload={"meta": {"args": body}}) == body


class Pair(SAFRSID):
    columns = [Column("group", String), Column("number", Integer)]
    primary_keys = ["group", "number"]
    parent_class = SimpleNamespace(colname_to_attrname=str)


@bounded
@given(st.text(alphabet=st.characters(exclude_characters="_"), max_size=24), integer)
def test_composite_id_round_trip_without_reserved_separator(group, number):
    row = SimpleNamespace(group=group, number=number)
    assert Pair.get_pks(Pair.get_id(row)) == vars(row)


@bounded
@given(st.text(min_size=1, max_size=30))
def test_location_preserves_unicode_without_raw_header_breaks(identifier):
    app = Flask(__name__)
    app.add_url_rule("/rows/<key>/", "row", lambda key: "")
    row = SimpleNamespace(_s_object_id="key", jsonapi_id=identifier)
    with app.test_request_context():
        location = _build_location_header("row", row)
    assert "\r" not in location and "\n" not in location
    url = urlsplit(location)
    assert not (url.scheme or url.netloc or url.query or url.fragment)
    assert unquote(url.path) == f"/rows/{identifier}/"


def resource(children):
    return {"type": "folders", "id": "root", "relationships": {"children": {"data": children}}}


documents = st.recursive(
    st.builds(lambda key: {"type": "files", "id": str(key)}, integer),
    lambda child: st.builds(resource, st.lists(child, min_size=1, max_size=3)),
    max_leaves=12,
)


def resource_count(node):
    if node["type"] == "files":
        return 1
    return 1 + sum(map(resource_count, node["relationships"]["children"]["data"]))


@bounded
@given(st.lists(documents, min_size=1, max_size=4))
def test_nested_jsonapi_resource_budget(rows):
    import pytest
    from safrs.errors import ValidationError
    from safrs.request import validate_json_payload

    payload = {"data": rows, "included": [{"type": "users", "id": "author"}]}
    count = sum(map(resource_count, rows)) + 1
    app = Flask(__name__)
    app.config.update(MAX_JSON_DEPTH=256, MAX_REQUEST_RESOURCES=count)
    with app.app_context():
        validate_json_payload(payload)
        app.config["MAX_REQUEST_RESOURCES"] = count - 1
        with pytest.raises(ValidationError):
            validate_json_payload(payload)


@bounded
@given(documents, text, integer, st.binary(max_size=64), st.datetimes())
def test_nested_serialization_round_trip(row, title, size, content, created):
    from safrs.json_encoder import SAFRSJSONEncoder

    doc = {"data": row, "meta": {"title": title, "size": size, "bytes": content, "created": created}}
    decoded = json.loads(json.dumps(doc, cls=SAFRSJSONEncoder))
    assert decoded["data"] == row
    assert decoded["meta"]["title"] == title
    assert decoded["meta"]["size"] == size
    assert bytes.fromhex(decoded["meta"]["bytes"]) == content
    assert type(created).fromisoformat(decoded["meta"]["created"]) == created


small = st.integers(min_value=1, max_value=30)


@bounded
@given(small, small, st.one_of(st.none(), st.integers(0, 100)), st.one_of(st.none(), small), small)
def test_named_page_combinations(number, size, offset, limit, parent_limit):
    from safrs.jsonapi_context import JsonApiContext
    from safrs.request import SAFRSRequest

    query = {"page[limit]": str(parent_limit), "page[offset]": "5",
             "page[notes][number]": str(number), "page[notes][size]": str(size)}
    if offset is not None:
        query["page[notes][offset]"] = str(offset)
    if limit is not None:
        query["page[notes][limit]"] = str(limit)
    expected = ((number - 1) * size if offset is None else offset, limit or size)
    context = JsonApiContext(query)
    assert context.get_relationship_page("notes") == expected
    assert context.get_relationship_page("other") == (0, parent_limit)
    request = SAFRSRequest.from_values(query_string=query)
    assert (request.get_page_offset("notes"), request.get_page_limit("notes")) == expected


@bounded
@given(small, small, st.integers(1, 150))
def test_numbered_pages_partition_a_collection(size, start, count):
    from safrs.jsonapi_context import JsonApiContext

    rows = list(range(count))
    result = []
    for number in range(start, count // size + 2):
        query = {"page[number]": str(number), "page[size]": str(size)}
        ctx = JsonApiContext(query)
        offset = ctx.get_page_offset()
        result.extend(rows[offset:offset + ctx.get_page_limit()])
    assert result == rows[(start - 1) * size:]


@bounded
@given(st.lists(st.sampled_from(["write", "manual", "disable", "begin", "end"]), min_size=1, max_size=35))
def test_transaction_state_transitions(actions):
    from safrs import tx
    from sqlalchemy.orm import Session

    class Manual:
        db_commit = False

    # A session-backed outer request with nested context-local requests.
    with Session() as session, tx._bind_session(session):
        session.info["_safrs_uow_active"] = True
        stack = []
        wrote, enabled = False, True
        try:
            for action in actions:
                if action == "begin":
                    stack.append((tx.begin_request(), wrote, enabled))
                    wrote, enabled = False, True
                elif action == "end" and stack:
                    token, wrote, enabled = stack.pop()
                    tx.end_request(token)
                elif action == "disable":
                    tx.disable_autocommit()
                    enabled = False
                elif action in ("write", "manual"):
                    tx.note_write(Manual if action == "manual" else object)
                    wrote = True
                    enabled = enabled and action != "manual"
                assert tx.in_request()
                assert tx.has_writes() == wrote
                assert tx.should_autocommit() == (wrote and enabled)
        finally:
            while stack:
                tx.end_request(stack.pop()[0])


@bounded
@given(st.sampled_from(["number", "size"]), st.text(alphabet="abc.-", max_size=8), small)
def test_malformed_numbered_page_has_controlled_outcome(field, value, valid):
    """Bad numbered input falls back to page one without losing a valid limit."""
    from safrs.jsonapi_context import JsonApiContext
    from safrs.request import SAFRSRequest

    query = {"page[number]": str(valid), "page[size]": str(valid), f"page[{field}]": value}
    req = SAFRSRequest.from_values(query_string=query)
    context = JsonApiContext(query)
    assert req.page_offset == context.get_page_offset() == 0
    assert req.page_limit == context.get_page_limit()
    assert req.get_page_limit("children") == req.page_limit
