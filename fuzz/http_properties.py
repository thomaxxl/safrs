"""Standalone HTTP properties over two real SAFRS adapters and an in-memory database."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode

from fastapi import FastAPI
from fastapi.testclient import TestClient
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from hypothesis import given, note, settings, strategies as st
from jsonschema import Draft4Validator
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

import safrs
from safrs import SAFRSBase, SafrsApi
from safrs.fastapi import SafrsFastAPI


db = SQLAlchemy()
http_cases = settings()
parents = st.integers(1, 3)
sizes = st.integers(1, 5)
offsets = st.integers(0, 9)
bad_page = st.one_of(
    st.sampled_from(["", "1.5", "1e2", "NaN", "--2", "[]"]),
    st.text(alphabet="a?.+é雪", min_size=1, max_size=12),
)
schema_path = Path(__file__).resolve().parents[1] / "tests" / "jsonapi-schema.json"
document_schema = Draft4Validator(json.loads(schema_path.read_text()))


class Shelf(SAFRSBase, db.Model):
    __tablename__ = "shelves"
    id = db.Column(db.Integer, primary_key=True)
    books = db.relationship("Volume", order_by="Volume.id")


class Volume(SAFRSBase, db.Model):
    __tablename__ = "volumes"
    id = db.Column(db.Integer, primary_key=True)
    shelf_id = db.Column(db.ForeignKey(Shelf.id))
    rank = db.Column(db.Integer)
    label = db.Column(db.String, nullable=True)
    pages = db.relationship("Leaf", order_by="Leaf.id")


class Leaf(SAFRSBase, db.Model):
    __tablename__ = "leaves"
    id = db.Column(db.Integer, primary_key=True)
    volume_id = db.Column(db.ForeignKey(Volume.id))


def books(parent):
    return [parent * 10 + i for i in range(1, 8)]


def leaves(book):
    return [book * 10 + i for i in range(1, 5)]


def seed(engine):
    db.metadata.create_all(engine)
    ids = [key for shelf in range(1, 4) for key in books(shelf)]
    with engine.begin() as conn:
        conn.execute(Shelf.__table__.insert(), [{"id": n} for n in range(1, 4)])
        conn.execute(Volume.__table__.insert(), [
            {"id": n, "shelf_id": n // 10, "rank": n % 3} for n in ids
        ])
        conn.execute(Leaf.__table__.insert(), [
            {"id": page, "volume_id": n} for n in ids for page in leaves(n)
        ])


@contextmanager
def client_for(backend):
    if backend == "flask":
        app = Flask(__name__)
        app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", PROPAGATE_EXCEPTIONS=False)
        db.init_app(app)
        with app.app_context():
            engine = db.engine
            seed(engine)
            api = SafrsApi(app, app_db=db, swaggerui_blueprint=False)
            api.expose(Shelf, Volume, Leaf)
        try:
            yield app.test_client()
        finally:
            engine.dispose()
    else:
        app = FastAPI()
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        seed(engine)
        sessions = scoped_session(sessionmaker(bind=engine))
        api = SafrsFastAPI(app, app_db=SimpleNamespace(session=sessions, Model=db.Model))
        for model in (Shelf, Volume, Leaf):
            api.expose_object(model)
        try:
            with TestClient(app, raise_server_exceptions=False) as client:
                yield client
        finally:
            sessions.remove()
            engine.dispose()


@pytest.fixture(scope="module", params=["flask", "fastapi"])
def http(request):
    backend = request.param
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(safrs, "DB", safrs.DB)
        with client_for(backend) as client:
            def get(path, params, expected=200):
                url = path + "?" + urlencode(params)
                note(f"{backend} GET {url}")
                response = client.get(url, headers={"Accept": "application/vnd.api+json"})
                assert response.status_code == expected, (url, response.status_code, response.text[:300])
                assert response.headers["content-type"].split(";")[0] == "application/vnd.api+json"
                doc = json.loads(response.data if backend == "flask" else response.content)
                if expected == 200:
                    assert "data" in doc and "errors" not in doc
                else:
                    assert "data" not in doc and doc["errors"]
                    assert isinstance(doc["errors"], list)
                    for error in doc["errors"]:
                        assert error.get("title") or error.get("detail")
                        if backend == "fastapi" or "status" in error:
                            assert str(error["status"]) == str(expected)
                return doc

            yield backend, get


@st.composite
def invalid_filters(draw):
    name = draw(st.sampled_from(["id", "rank", "shelf_id"]))
    value = draw(st.integers(-10, 99))
    clause = {"name": name, "op": "eq", "val": value}
    return draw(st.sampled_from([
        {"filter": json.dumps(clause)[:-1]},
        {"filter": json.dumps([clause, None])},
        {"filter": json.dumps(dict(clause, op="unsupported"))},
        {"filter[" + name + "]junk": str(value)},
        {"filter[" + name + "]": str(value) + ",bad"},
        {"filter[]": str(value)},
    ]))


@http_cases
@given(parents, invalid_filters(), st.booleans())
def test_http_malformed_filter(http, parent, params, collection):
    _, get = http
    get("/volumes/" if collection else f"/shelves/{parent}/books", params, 400)


@http_cases
@given(parents, st.integers(0, 2), offsets, sizes, st.booleans())
def test_http_filtered_sorted_relationship(http, parent, rank, offset, limit, descending):
    _, get = http
    doc = get(f"/shelves/{parent}/books", {
        "filter[rank]": rank, "sort": "-id" if descending else "id",
        "page[offset]": offset, "page[limit]": limit,
    })
    matching = sorted((n for n in books(parent) if n % 3 == rank), reverse=descending)
    assert [int(item["id"]) for item in doc["data"]] == matching[offset:offset + limit]


@http_cases
@given(parents, st.integers(1, 6), sizes, st.booleans())
def test_http_multikey_sort_numbered_page(http, parent, number, size, descending):
    _, get = http
    doc = get(f"/shelves/{parent}/books", {
        "sort": "-rank,id" if descending else "rank,-id", "page[number]": number, "page[size]": size,
    })
    ordered = sorted(books(parent), key=lambda n: (n % 3, -n), reverse=descending)
    assert [int(row["id"]) for row in doc["data"]] == ordered[(number - 1) * size:number * size]


@http_cases
@given(parents, st.integers(11, 25), st.booleans())
def test_http_sort_term_limit(http, parent, count, reverse):
    _, get = http
    get(f"/shelves/{parent}/books", {"sort": ",".join(["-rank" if reverse else "id"] * count)}, 400)


@http_cases
@given(parents, st.sampled_from(["number", "size", "limit", "offset"]),
       bad_page, sizes)
def test_http_malformed_page(http, parent, field, invalid, size):
    _, get = http
    params = {"page[limit]": size, f"page[{field}]": invalid, "sort": "id"}
    if field == "number":
        params["page[size]"] = size
    elif field == "size":
        params["page[number]"] = 2
    doc = get(f"/shelves/{parent}/books", params)
    expected = books(parent) if field == "limit" else books(parent)[:size]
    assert [int(row["id"]) for row in doc["data"]] == expected


@http_cases
@given(parents, offsets, sizes, sizes, sizes)
def test_http_nested_include_pages(http, first, offset, limit, number, size):
    _, get = http
    doc = get("/shelves/", {
        "sort": "id", "include": "books.pages", "page[offset]": first - 1, "page[limit]": 2,
        "page[books][offset]": offset, "page[books][limit]": limit,
        "page[pages][number]": number, "page[pages][size]": size,
    })
    assert [int(row["id"]) for row in doc["data"]] == list(range(first, min(4, first + 2)))
    included = doc.get("included", [])
    by_key = {(row["type"], row["id"]): row for row in included}
    assert len(by_key) == len(included)
    expected = set()
    for shelf in doc["data"]:
        selected = books(int(shelf["id"]))[offset:offset + limit]
        rel = shelf["relationships"]["books"]
        assert rel["meta"]["total"] == 7
        assert [int(row["id"]) for row in rel["data"]] == selected
        for book in selected:
            key = (Volume._s_type, str(book))
            expected.add(key)
            pages = by_key[key]["relationships"]["pages"]
            wanted = leaves(book)[(number - 1) * size:number * size]
            assert pages["meta"]["total"] == 4
            assert [int(row["id"]) for row in pages["data"]] == wanted
            expected.update((Leaf._s_type, str(n)) for n in wanted)
    assert set(by_key) == expected


@http_cases
@given(parents, st.text(alphabet="abcxyz", min_size=1, max_size=12))
def test_http_unknown_nested_include(http, parent, suffix):
    _, get = http
    get(f"/shelves/{parent}/", {"include": "books.missing_" + suffix}, 400)


@http_cases
@given(parents, st.text(alphabet="abcxyz", min_size=1, max_size=12))
def test_http_unknown_sort_field(http, parent, suffix):
    backend, get = http
    # These fixtures construct each adapter with the environment's default mode.
    permissive = backend == "fastapi" and os.environ.get("SAFRS_JSONAPI_MODE", "legacy") == "legacy"
    doc = get(f"/shelves/{parent}/books", {"sort": "missing_" + suffix + ",-id"},
              200 if permissive else 400)
    if permissive:
        assert [int(row["id"]) for row in doc["data"]] == books(parent)[::-1]


@http_cases
@given(parents, sizes)
def test_http_document_schema(http, parent, size):
    _, get = http
    doc = get(f"/shelves/{parent}/books", {"include": "pages", "page[limit]": size})
    document_schema.validate(doc)


@http_cases
@given(parents, sizes, st.sampled_from(["number", "size", "offset", "limit"]), bad_page)
def test_http_malformed_nested_page(http, parent, offset, field, invalid):
    _, get = http
    doc = get("/shelves/", {
        "filter[id]": parent, "include": "books.pages", "page[limit]": 1,
        "page[books][offset]": offset, "page[books][limit]": 2,
        "page[pages][number]": 2, "page[pages][size]": 2, f"page[pages][{field}]": invalid,
    })
    assert [int(row["id"]) for row in doc["data"]] == [parent]
    selected = books(parent)[offset:offset + 2]
    linked = doc["data"][0]["relationships"]["books"]["data"]
    assert [int(row["id"]) for row in linked] == selected
    # Invalid numbered pairs inherit the outer limit. A valid pair takes
    # precedence over a malformed offset or limit.
    window = slice(1) if field in ("number", "size") else slice(2, 4)
    expected = sorted(n for book in selected for n in leaves(book)[window])
    assert sorted(int(row["id"]) for row in doc["included"] if row["type"] == Leaf._s_type) == expected
