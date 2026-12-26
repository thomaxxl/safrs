"""Schema and identifier contracts for non-default SQLAlchemy models."""
import datetime as dt
import enum
import json
from types import SimpleNamespace
from uuid import UUID

import pytest
from flask import Flask
from sqlalchemy import Column, Integer, MetaData, String, Table
from sqlalchemy.types import UserDefinedType

from safrs import AuthorizationRegistry
from safrs.errors import SystemValidationError, ValidationError
from safrs.json_encoder import _SAFRSJSONEncoder
from safrs.safrs_types import SAFRSID, _static_column_sample
from safrs.swagger_doc import Schema, _safe_column_python_type, encode_schema, schema_from_object


@pytest.fixture
def schema_context(monkeypatch):
    app = Flask(__name__)
    app.json_encoder = json.JSONEncoder
    monkeypatch.setattr(Schema, "_references", {})
    monkeypatch.setattr(Schema, "_reference_count", [])
    with app.app_context():
        yield


def test_schema_examples_and_unknown_constructor_arguments(schema_context):
    values = {"active": False, "count": 0, "nested": {"id": 2}, "empty": [], "absent": None}
    model = schema_from_object("Envelope", values)
    props = model.properties
    assert props["active"] == {"type": "boolean", "example": False}
    assert props["count"] == {"type": "integer", "example": 0}
    assert props["nested"]["example"] == {"id": 2}
    assert props["empty"]["items"] == {}
    assert props["absent"] == {"type": "string", "example": ""}
    assert model(active=True).active is True
    with pytest.raises(SystemValidationError):
        model(undeclared=True)
    with pytest.raises(SystemValidationError):
        schema_from_object("Unsupported", object())
    assert schema_from_object("Envelope", values) is model
    assert schema_from_object("Envelope", "different") is not model


@pytest.mark.parametrize("value,kind", [
    ("abc", "string"), (True, "boolean"), (123, "integer"), (dt.date(2024, 2, 29), "string"),
])
def test_scalar_schema_type_is_not_confused_by_python_subclasses(schema_context, value, kind):
    assert schema_from_object("Scalar", value).properties["type"] == kind


def test_float_example_preserves_other_schema_fields(schema_context):
    fields = schema_from_object("Amounts", {"label": "test", "amount": 1.25}).properties
    assert fields == {
        "label": {"type": "string", "example": "test"},
        "amount": {"type": "number", "example": 1.25},
    }


def test_unsupported_example_falls_back_only_for_its_own_field(schema_context):
    fields = schema_from_object("Mixed", {"rate": 0.0, "unknown": object(), "count": 2}).properties
    assert fields == {
        "rate": {"type": "number", "example": 0.0},
        "unknown": {"type": "string", "example": ""},
        "count": {"type": "integer", "example": 2},
    }


def test_encoding_fallbacks_preserve_empty_and_temporal_values(schema_context):
    assert encode_schema(dt.timedelta(days=1)) == "1 day, 0:00:00"
    encode = _SAFRSJSONEncoder._encode_primitive
    assert encode(None) == (True, None)
    assert encode(dt.timedelta(seconds=1)) == (True, "0:00:01")
    success, values = encode({0, 1})
    assert success and sorted(values) == [0, 1]


def test_enum_values_encode_as_their_value():
    class Color(enum.Enum):
        RED = "r"
        COUNT = 3

    encode = _SAFRSJSONEncoder._encode_primitive
    assert encode(Color.RED) == (True, "r")
    assert encode(Color.COUNT) == (True, 3)


def test_unsupported_identity_type_cannot_register_but_docs_can_be_generated():
    from sqlalchemy.orm import declarative_base

    class Opaque(UserDefinedType):
        cache_ok = True

    base = declarative_base()

    class Unknown(base):
        __tablename__ = "opaque_identity"
        id = Column(Opaque, primary_key=True)

    class UnknownId(SAFRSID):
        columns = [Unknown.__table__.c.id]

    assert _safe_column_python_type(UnknownId.columns[0]) is None
    assert UnknownId.gen_id() is None
    assert _static_column_sample(UnknownId.columns[0]) == ""
    registry = AuthorizationRegistry(metadata=base.metadata)
    with pytest.raises(TypeError, match="unsupported"):
        registry.register(Unknown, key="unknown")
    assert not registry.is_registered(Unknown)
    assert _static_column_sample(SimpleNamespace(type=object())) == ""
    assert _static_column_sample(SimpleNamespace(type=SimpleNamespace(python_type=dt.timezone))) == ""


def test_single_key_external_name_and_integer_validation():
    table = Table("keys", MetaData(), Column("external", Integer, primary_key=True))

    class Row:
        local = 42

        @staticmethod
        def colname_to_attrname(name):
            assert name == "external"
            return "local"

    class Key(SAFRSID):
        columns = [table.c.external]
        primary_keys = ["external"]
        parent_class = Row

    assert Key.get_id(Row()) == "42"
    assert Key.validate_id("0") == 0
    assert Key.get_pks("0") == {"local": 0}
    assert Key.gen_id() is None
    with pytest.raises(ValidationError):
        Key.validate_id("1.2")
    with pytest.raises(KeyError):
        Key.extract_pks({"id": ""})


def test_composite_key_round_trip_with_custom_separator_and_zero():
    class Key(SAFRSID):
        columns = [Column("region", String), Column("number", Integer)]
        primary_keys = ["region", "number"]
        delimiter = "::"
        parent_class = SimpleNamespace(colname_to_attrname=str)

    row = SimpleNamespace(region="eu_west", number=0)
    assert Key.get_id(row) == "eu_west::0"
    assert Key.extract_pks(vars(row)) == vars(row)
    assert Key.get_pks(Key.get_id(row)) == vars(row)
    assert object.__new__(Key).name == "region::number"
    assert UUID(Key.gen_id()).version == 4
    for malformed in ("eu_west", "eu::west::0"):
        with pytest.raises(ValidationError):
            Key.get_pks(malformed)


def test_unknown_sqlalchemy_type_is_not_used_as_a_value_converter():
    from typing import Any
    from safrs.attr_parse import parse_attr
    from safrs.filtering import coerce_filter_values
    from safrs.fastapi.schemas.from_sqlalchemy import _safe_python_type

    class Opaque(UserDefinedType):
        cache_ok = True

    column = Column(Opaque())
    assert parse_attr(column, "opaque") == "opaque"
    assert coerce_filter_values(column, "a,b", "custom") == ["a", "b"]
    assert _safe_python_type(column) is Any
