"""Exercise the Docker demo backend without a container or persistent data."""
from pathlib import Path
from runpy import run_path
from shutil import copyfile

import pytest
from fastapi.testclient import TestClient

import safrs

DEMO = Path(__file__).resolve().parents[1] / "examples" / "docker_fastapi_demo"


def test_northwind_uses_request_sessions_and_shipped_metadata(monkeypatch, tmp_path):
    backend = DEMO / "backend"
    db = tmp_path / "northwind.sqlite"
    copyfile(backend / "data/northwind.sqlite", db)
    monkeypatch.setenv("NORTHWIND_DB_PATH", str(db))
    monkeypatch.setenv("NORTHWIND_API_PREFIX", "/api")
    monkeypatch.delenv("NORTHWIND_ADMIN_YAML_PATH", raising=False)
    monkeypatch.syspath_prepend(str(backend / "src"))
    from northwind_backend import create_fastapi_app

    original_db = safrs.DB
    app = create_fastapi_app()
    runtime = app.state.safrs_runtime
    try:
        assert safrs.DB is original_db
        assert app.state.safrs_api.session_factory is runtime.session.session_factory
        with TestClient(app) as client:
            assert client.get("/healthz").json()["status"] == "ok"
            assert client.get("/ui/admin/admin.yaml").content == (DEMO / "reference/nw-admin.yaml").read_bytes()
            assert "/api/Customer" in client.get("/openapi.json").json()["paths"]
            result = client.get("/api/Customer", params={"page[limit]": 1})
            assert result.status_code == 200, result.text
            assert len(result.json()["data"]) == 1
            assert result.json()["data"][0]["type"] == "Customer"
    finally:
        runtime.session.remove()
        runtime.engine.dispose()


@pytest.mark.parametrize(
    "script,db_env,resource",
    [
        ("demo_relationship.py", "DEMO_RELATIONSHIP_DB_URI", "Users"),
        ("mini_examples/ex06_filtering.py", "EX06_FILTERING_DB_URI", "People"),
        ("mini_examples/ex08_rpc.py", "EX08_RPC_DB_URI", "Orders"),
        ("mini_examples/ex11_search.py", "EX11_SEARCH_DB_URI", "Users"),
    ],
)
def test_demo_examples_seed_and_read_with_local_binding(monkeypatch, tmp_path, script, db_env, resource):
    examples = DEMO / "examples"
    monkeypatch.syspath_prepend(str(examples))
    monkeypatch.setenv(db_env, f"sqlite:///{tmp_path / 'demo.sqlite'}")
    original_db = safrs.DB
    example = run_path(str(examples / script))
    assert safrs.DB is original_db
    with TestClient(example["app"]) as client:
        response = client.get(f"{example['EXAMPLE_PREFIX']}/api/{resource}", params={"page[limit]": 1})
        assert response.status_code == 200, response.text
        assert len(response.json()["data"]) == 1
