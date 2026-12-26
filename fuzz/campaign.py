"""Additional generated endpoint and state transition checks."""
import json
import os
from contextlib import ExitStack, contextmanager
from hypothesis import given, note, settings, strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant
import pytest
from http_properties import books, client_for, leaves

values = st.text(max_size=80)
pages = st.one_of(st.integers(-(2**63), 2**63), values)


def request(client, path, method="GET", data=None):
    headers = {"Accept": "application/vnd.api+json"}
    if data is not None:
        headers["Content-Type"] = "application/vnd.api+json"
    body = json.dumps({"data": data}) if data is not None else None
    if hasattr(client, "open"):
        r = client.open(path, method=method, headers=headers, data=body)
        raw = r.data
    else:
        r = client.request(method, path, headers=headers, content=body)
        raw = r.content
    note((method, path, data, r.status_code, raw[:400]))
    assert r.status_code < 500
    return r.status_code, json.loads(raw) if raw else {}


@pytest.fixture(scope="module")
def pair():
    with ExitStack() as stack:
        yield [stack.enter_context(client_for(b)) for b in ("flask", "fastapi")]


@settings()
@given(st.integers(1, 3), st.integers(0, 2), st.integers(0, 15),
       st.integers(1, 10), st.booleans())
def test_backend_parity(pair, parent, rank, offset, limit, reverse):
    from urllib.parse import urlencode
    params = {"filter[rank]": rank, "sort": "-id" if reverse else "id",
              "page[offset]": offset, "page[limit]": limit, "include": "pages"}
    path = f"/shelves/{parent}/books?" + urlencode(params)
    documents = [request(c, path) for c in pair]
    expected = sorted([n for n in books(parent) if n % 3 == rank], reverse=reverse)[offset:offset+limit]
    for status, doc in documents:
        assert status == 200
        assert [int(r["id"]) for r in doc["data"]] == expected
    def semantic(doc):
        return [(r["type"], r["id"], r["attributes"],
                 r["relationships"]["pages"]["data"]) for r in doc["data"]]
    assert semantic(documents[0][1]) == semantic(documents[1][1])


@settings()
@given(st.sampled_from(["filter", "sort", "page[offset]", "page[limit]",
                       "page[number]", "page[size]", "include", "page[pages][size]"]), pages)
def test_adversarial_queries(pair, key, value):
    from urllib.parse import urlencode
    path = "/volumes/?" + urlencode({key: value, "include": "pages"} if key != "include" else {key: value})
    for client in pair:
        status, doc = request(client, path)
        assert status in (200, 400, 404, 422)
        if status == 200:
            assert isinstance(doc["data"], list)
            assert "errors" not in doc
        else:
            assert doc.get("errors")


def machine(backend):
    class Transactions(RuleBasedStateMachine):
        def __init__(self):
            super().__init__()
            self.scope = client_for(backend)
            self.client = self.scope.__enter__()
            self.expected = {n: n % 3 for p in range(1,4) for n in books(p)}

        @rule(identifier=st.integers(11,17), rank=st.integers(-10000,10000))
        def update(self, identifier, rank):
            status, _ = request(self.client, f"/volumes/{identifier}/", "PATCH",
                                {"type": "Volume", "id": str(identifier), "attributes": {"rank": rank}})
            assert status in (200,204)
            self.expected[identifier] = rank

        @rule(identifier=st.integers(11,17), rank=st.integers(-10000,10000))
        def reject_identity_mismatch(self, identifier, rank):
            status, _ = request(self.client, f"/volumes/{identifier}/", "PATCH",
                                {"type": "Volume", "id": "9999", "attributes": {"rank": rank}})
            assert 400 <= status < 500

        @rule(rank=st.integers(-10000, 10000))
        def create_then_delete(self, rank):
            status, doc = request(self.client, "/volumes/", "POST",
                                  {"type": "Volume", "attributes": {"rank": rank}})
            assert status == 201
            identifier = doc["data"]["id"]
            status, row = request(self.client, f"/volumes/{identifier}/")
            assert status == 200 and row["data"]["attributes"]["rank"] == rank
            status, _ = request(self.client, f"/volumes/{identifier}/", "DELETE")
            assert status in (200, 204)
            status, _ = request(self.client, f"/volumes/{identifier}/")
            assert status == 404

        @invariant()
        def persisted_state(self):
            status, doc = request(self.client, "/volumes/?sort=id&page[limit]=100")
            assert status == 200
            assert {int(r["id"]): r["attributes"]["rank"] for r in doc["data"]} == self.expected

        def teardown(self):
            self.scope.__exit__(None,None,None)
    case = Transactions.TestCase
    sequence_budget = {"smoke": 40, "standard": 100, "deep": 1000, "overnight": 10000}
    case.settings = settings(max_examples=sequence_budget[os.environ.get("SAFRS_FUZZ_PROFILE", "smoke")])
    return case


TestFlaskTransactions = machine("flask")
TestFastAPITransactions = machine("fastapi")


json_values = st.recursive(
    st.one_of(st.none(), st.booleans(), st.integers(), values),
    lambda children: st.one_of(st.lists(children, max_size=5),
                              st.dictionaries(st.text(max_size=12), children, max_size=5)),
    max_leaves=20,
)


@settings()
@given(json_values)
def test_recursive_filter_documents(pair, value):
    from urllib.parse import urlencode
    for client in pair:
        request(client, "/volumes/?" + urlencode({"filter": json.dumps(value)}))


@pytest.fixture(scope="module", params=["flask", "fastapi"])
def writable_client(request):
    with client_for(request.param) as client:
        yield client


@settings()
@given(st.one_of(st.none(), st.text(max_size=256)))
def test_unicode_serialization(writable_client, label):
    client = writable_client
    status, doc = request(client, "/volumes/", "POST",
                          {"type": "Volume", "attributes": {"rank": 0, "label": label}})
    assert status == 201
    status, persisted = request(client, f"/volumes/{doc['data']['id']}/")
    assert status == 200 and persisted["data"]["attributes"]["label"] == label
    status, _ = request(client, f"/volumes/{doc['data']['id']}/", "DELETE")
    assert status in (200, 204)


@pytest.fixture(scope="module", params=["flask", "fastapi"])
def rollback_client(request):
    """Reuse a seeded database only while every example succeeds."""
    with ExitStack() as stack:
        client = None

        @contextmanager
        def example():
            nonlocal client
            if client is None:
                client = stack.enter_context(client_for(request.param))
            try:
                yield client
            except BaseException:
                # Hypothesis may replay or shrink the failure in this fixture.
                # Discard any partial write before the next example.
                client = None
                stack.close()
                raise

        yield example


def _read_rollback_data(client, path):
    status, doc = request(client, path)
    if status != 200:
        raise AssertionError(f"GET {path} returned {status}, expected 200")
    return doc["data"]


@settings()
@given(st.integers(-100000, 100000))
def test_invalid_relationship_does_not_partially_write(rollback_client, rank):
    with rollback_client() as client:
        path = "/volumes/11/?include=pages"
        before = _read_rollback_data(client, path)
        if before["attributes"]["rank"] != 11 % 3:
            raise AssertionError(f"Unexpected initial rank for volume 11: {before['attributes']['rank']}")
        pages_before = before["relationships"]["pages"]["data"]
        if [int(row["id"]) for row in pages_before] != leaves(11):
            raise AssertionError(f"Unexpected initial pages for volume 11: {pages_before!r}")

        status, _ = request(client, "/volumes/11/", "PATCH", {
            "type": "Volume", "id": "11", "attributes": {"rank": rank},
            "relationships": {"pages": {"data": [{"type": "Leaf", "id": "999999"}]}},
        })
        if status != 404:
            raise AssertionError(f"PATCH with a missing page returned {status}, expected 404")

        after = _read_rollback_data(client, path)
        if after["attributes"] != before["attributes"]:
            raise AssertionError(f"Rejected PATCH changed volume attributes to {after['attributes']!r}")
        if after["relationships"]["pages"]["data"] != pages_before:
            raise AssertionError("Rejected PATCH changed volume 11's page linkage")

        collection = _read_rollback_data(client, "/volumes/?sort=id&page[limit]=100")
        actual = [(int(row["id"]), row["attributes"]["rank"]) for row in collection]
        expected = [(n, n % 3) for parent in range(1, 4) for n in books(parent)]
        if actual != expected:
            raise AssertionError(f"Unexpected volume IDs or ranks after rejected PATCH: {actual!r}")
