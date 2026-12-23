# Install and run

Use a fresh copy of [starter](../starter/). Run these commands from the copy. Setup downloads pinned dependencies from GitHub, PyPI and npm. Tested with Python 3.12 and Node 24.

```bash
./setup.sh
./run.sh
```

| Address | Returns |
| --- | --- |
| http://127.0.0.1:5173/ | React-admin via Vite |
| http://127.0.0.1:5656/docs | Interactive FastAPI docs |
| http://127.0.0.1:5656/jsonapi.json | OpenAPI paths and schemas |
| http://127.0.0.1:5656/api/Customer | JSON:API collection |
| http://127.0.0.1:5656/ui/admin/admin.yaml | Generated client schema |
| http://127.0.0.1:5656/healthz | Liveness |

Ctrl-C stops both processes. For alternate ports and a fresh database use

```bash
API_PORT=5658 UI_PORT=5174 STARTER_DB="$PWD/another.sqlite" ./run.sh
```

The default file is `backend/demo.sqlite`. A new database receives sample rows once. Restarting preserves edits. Choose a new path for a fresh demo.

## Verify the copy

```bash
(cd frontend && npx playwright install chromium)
./verify.sh
```

Verification runs Python HTTP tests, the TypeScript compiler, a Vite production build and Chromium against development servers on 15657 and 15174. The API tests and browser tests each own their database. The test for a deleted customer intentionally requests a missing ID.

## Dependency sources

[setup.sh](../starter/setup.sh) installs SAFRS at `495974a5` with [two FastAPI fixes](../starter/backend/safrs-fastapi.patch) in a temporary clone. They finish transactions before success responses and preserve parent URLs, totals and adjacent links for relationship pages. The script builds `safrs-jsonapi-client` at `2c478a41` with the [local autoload patch](../starter/frontend/safrs-jsonapi-client.patch) in `tmp/` before npm installs the local file dependency.

To use an existing checkout containing those fixes, run `SAFRS_SOURCE=/absolute/path/to/safrs ./setup.sh`. This installs a snapshot and skips the bundled patch. Rerun setup after changing that source. Set `PYTHON_BIN` to select another Python 3.12 executable.
