# Test SAFRS

Run these commands from the repository root in a fresh Python environment.
The `test` extra installs both adapters, pytest, Hypothesis and LogicBank.
Use `.[dev]` instead for the packaging and documentation tools.

```sh
python -m pip install -e ".[test]"
python -m pip check
python -m pytest -q tests --ignore=tests/performance
python -m pytest -q tests/performance
python -m pytest -q tests/check_fastapi_logicbank.py
SAFRS_FUZZ_DATABASE="$PWD/.hypothesis/safrs" SAFRS_FUZZ_PROFILE=smoke \
  python -m pytest -q fuzz/properties.py fuzz/http_properties.py fuzz/campaign.py
```

To exercise the opt-in behavior, repeat the test and fuzz commands with
`SAFRS_JSONAPI_MODE=strict`. The [JSON:API audit](jsonapi/README.md)
checks both modes against the same examples. Run LogicBank in a separate
process to keep its SQLAlchemy listeners isolated.

See the [fuzz profiles](../fuzz/README.md) for longer campaigns and the
[playbook quickstart](../safrs_playbook/docs/quickstart.md) for browser tests.

## Docker integration tests

[safrs-example](https://github.com/thomaxxl/safrs-example/tree/feature/local-docker-tests#readme)
tests Flask and FastAPI with disposable PostgreSQL and SQLite databases.
See its README for Docker and Python 3.12 requirements and coverage reports.

From the SAFRS repository root, clone the suite once into a sibling directory.
Set `SAFRS_SOURCE` to test your working tree, including uncommitted changes.

```sh
git clone --branch feature/local-docker-tests https://github.com/thomaxxl/safrs-example.git ../safrs-example
SAFRS_SOURCE="$PWD" ../safrs-example/run.sh --docker-context default all
```

Replace `default` with your Docker context if needed. The `all` command includes
core, performance and LogicBank tests. Run fuzz tests separately.

## Verify the package

Build from a clean checkout into an empty directory. The default build creates
the wheel from the source distribution. Test both artifacts outside the source
tree with isolated imports and use a separate virtual environment for each install.

```sh
out=$(mktemp -d)
python -m build --outdir "$out"
python -m twine check --strict "$out"/*.whl "$out"/*.tar.gz
python -m venv "$out/plain"
"$out/plain/bin/python" -m pip install "$out"/*.whl
"$out/plain/bin/python" -m pip check
"$out/plain/bin/python" -I tests/check_install.py flask
```

The [installation job](../.github/workflows/python-app.yml) also exercises
the FastAPI extra and a direct source archive install.
