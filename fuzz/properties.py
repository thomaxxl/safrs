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
