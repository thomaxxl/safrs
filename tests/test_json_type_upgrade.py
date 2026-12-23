"""Synthetic SAFRS 3.2 PickleType rows read by the 3.3 JSONType."""
from __future__ import annotations

import json
import pickle
from typing import Any

import pytest
from sqlalchemy import Column, Integer, MetaData, Table, create_engine, select
from sqlalchemy.types import PickleType

from safrs import _legacy_json
from safrs.safrs_types import JSONType


@pytest.mark.parametrize("protocol", range(6))
def test_mixed_storage_and_explicit_rewrite(protocol: int, monkeypatch: pytest.MonkeyPatch) -> None:
    engine = create_engine("sqlite://")
    records = Table("records", MetaData(), Column("id", Integer, primary_key=True), Column("doc", JSONType()))
    records.create(engine)
    # SAFRS 3.2's inherited PickleType.bind_processor serialized the Python value directly.
    encode = PickleType(protocol=protocol).bind_processor(engine.dialect)
    assert encode is not None
    shared = {"text": "東京 🐍\n", "values": [True, False, None, -1, 2**80, 1.25]}
    values = [
        None, True, 0, 3.25, "", "null", '{"already":"text"}', [], {},
        [shared, shared], list(range(2100)), "x" * 70000, [{"key": i} for i in range(400)],
    ]
    with engine.begin() as conn:
        conn.exec_driver_sql("insert into records values (?, ?)", [(i, encode(v)) for i, v in enumerate(values)])
        conn.execute(records.insert().values(id=len(values), doc={"new": True}))

        def forbidden(*args: Any, **kwargs: Any) -> None:
            pytest.fail("A pickle loader was called")

        for name in ("load", "loads", "Unpickler"):
            monkeypatch.setattr(pickle, name, forbidden)
        raw = "select doc from records order by id"
        before = conn.exec_driver_sql(raw).scalars().all()
        assert before[-1] == b'{"new": true}'
        rows = conn.execute(select(records.c.doc).order_by(records.c.id)).scalars().all()
        assert rows == values + [{"new": True}]
        assert [type(v) for v in rows[:-1]] == [type(v) for v in values]
        assert conn.exec_driver_sql(raw).scalars().all() == before
        conn.execute(records.update().where(records.c.id == 1).values(doc=shared))
        after = conn.exec_driver_sql(raw).scalars().all()
        assert after[1] == json.dumps(shared).encode()
        assert after[:1] == before[:1] and after[2:] == before[2:]


def test_frozen_320_row_and_binary_buffers() -> None:
    # Produced with SAFRS 3.2.0 and SQLAlchemy 2.0.48 on SQLite.
    row = bytes.fromhex("80059519000000000000007d948c0464656d6f945d9428884b2a8c04746573749465732e")
    for wrap in (bytes, bytearray, memoryview):
        assert JSONType().process_result_value(wrap(row), None) == {"demo": [True, 42, "test"]}
        assert JSONType().process_result_value(wrap(b'{"ok":1}'), None) == {"ok": 1}


def test_reducer_is_never_called() -> None:
    class NonJson:
        def __reduce__(self) -> Any:
            return _record_call, ()

    _calls.clear()
    for protocol in range(6):
        raw = pickle.dumps({"nested": [NonJson()]}, protocol=protocol)
        with pytest.raises(ValueError):
            JSONType().process_result_value(raw, None)
    assert not _calls


_calls: list[bool] = []


def _record_call() -> None:
    _calls.append(True)


@pytest.mark.parametrize("raw", [
    b"", b"bad data", b"\x80\x06N.", b"\x80\x05h\x00.", b"\x80\x05R.",
    b"\x80\x05\x95" + b"\xff" * 8 + b"N.", b"\x80\x05\x8d" + b"\xff" * 8,
    b"]a.", b"}(Nu.", b"NN.", b"(N.", b"N.N.", b"\x80\x05K\x01\x94",
    pickle.dumps({1: "not a string key"}), pickle.dumps(b"bytes"), pickle.dumps((1, 2)),
    pickle.dumps(float("inf")), pickle.dumps(2**15000), pickle.dumps({"ok": True}) + b"trailing",
])
def test_corrupt_or_non_json_rows_fail_closed(raw: bytes) -> None:
    with pytest.raises(ValueError, match="Invalid or unsupported legacy JSONType value"):
        JSONType().process_result_value(raw, None)


def test_cycles_depth_and_expansion_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    cyclic: list[Any] = []
    cyclic.append(cyclic)
    deep: list[Any] = []
    for _ in range(110):
        deep = [deep]
    for item in (cyclic, deep):
        with pytest.raises(ValueError):
            JSONType().process_result_value(pickle.dumps(item), None)

    monkeypatch.setattr(_legacy_json, "_MAX_BYTES", 512)
    repeated = "a" * 100
    for item in ("a" * 600, [repeated] * 10):
        with pytest.raises(ValueError):
            JSONType().process_result_value(pickle.dumps(item), None)
    monkeypatch.setattr(_legacy_json, "_MAX_OPS", 256)
    graph: list[Any] = [None]
    for _ in range(12):
        graph = [graph, graph]
    with pytest.raises(ValueError):
        JSONType().process_result_value(pickle.dumps(graph), None)
    # Legacy limits do not change the ordinary JSON path.
    assert JSONType().process_result_value(json.dumps(repeated * 10).encode(), None) == repeated * 10
