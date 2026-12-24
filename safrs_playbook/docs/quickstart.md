# Install and run

Run these commands from [starter](../starter/) in a SAFRS checkout. Setup installs the checkout with the FastAPI extra and downloads the other dependencies from GitHub, PyPI and npm. Tested with Python 3.12 and Node 24.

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

## Standalone copy

To develop outside the repository, export the committed starter without copying an existing database, virtual environment or build output. From the SAFRS Git checkout root, run

```bash
source_dir="$PWD"
mkdir "$HOME/my_app" &&
  git archive HEAD:safrs_playbook/starter | tar -x -C "$HOME/my_app" &&
  cd "$HOME/my_app" &&
  SAFRS_SOURCE="$source_dir" ./setup.sh &&
  ./run.sh
```

Use the source override until SAFRS 3.3.0 is on PyPI. A standalone copy without an override requests `safrs[fastapi]==3.3.0`. Keep using the override when testing a local build.

## Verify the app

```bash
(cd frontend && npx playwright install chromium)
./verify.sh
```

Verification runs Python HTTP tests, the TypeScript compiler, a Vite production build and Chromium against development servers on 15657 and 15174. The API tests and browser tests each own their database. The test for a deleted customer intentionally requests a missing ID.

## Dependency sources

[setup.sh](../starter/setup.sh) accepts an absolute source directory or wheel path in `SAFRS_SOURCE` and requests the FastAPI extra in both cases. Installation copies the package into `.venv`. Rerun setup after changing the source. When comparing wheels with the same version, use a fresh starter for each wheel. Set `PYTHON_BIN` to select another Python 3.12 executable.

The script builds `safrs-jsonapi-client` at `4dc5299a` with the [error handling patch](../starter/frontend/safrs-jsonapi-client.patch) in `tmp/` before npm installs the local file dependency.
