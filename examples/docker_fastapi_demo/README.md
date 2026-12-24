# Northwind demo

Run the FastAPI adapter, a React-admin application and five small SAFRS examples
together. The image installs the SAFRS package from **this checkout** with the
`fastapi` extra. No published wheel is required.

## Run locally

From the repository root, use Docker Compose with BuildKit enabled.

```bash
cd examples/docker_fastapi_demo
docker compose up --build
```

Open [the demo](http://127.0.0.1:8000/) or choose a route below. Set
`DEMO_PORT=9090` before the command to change the host port. The port binds to
loopback because this teaching app includes a Vite development server, writable
sample data and demonstration credentials. Keep it local.

| Path | What to try |
| --- | --- |
| `/admin-app/` | Browse the Northwind resources in React-admin |
| `/docs` | Explore the Northwind API |
| `/api/Customer` | Read a JSON:API collection |
| `/ui/admin/admin.yaml` | Inspect the frontend schema |
| `/api_demo_relationship/docs` | Follow the relationship between users and books |
| `/api_demo_jwt/docs` | Obtain a demo bearer token at `POST /api_demo_jwt/login` |
| `/api_ex06_filtering/docs` | Try custom filters |
| `/api_ex08_rpc/docs` | Call a class-level RPC |
| `/api_ex11_search/docs` | Run a search |

The landing page also links to the source under `/code/`. Nginx serves the page
and proxies the applications. On first startup, the container copies
`backend/data/northwind.sqlite` into the `northwind_demo_data` volume. The volume
persists across restarts. Stop the demo with `docker compose down`.

## Develop against the checkout

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

The override mounts this example at `/demo` and the repository's `safrs/`
package read-only at `/workspace/safrs`. Uvicorn watches the backend, bundled
examples and package. Vite watches the frontend. Rebuild when changing
dependencies or the entrypoint. The [backend](backend/README.md) and
[frontend](frontend/README.md) can also run separately.

Compose uses the repository root as the build context. The Dockerfile-specific
ignore file selects the package, packaging metadata and demo inputs. To build
the image directly from the repository root, use
`docker build -f examples/docker_fastapi_demo/Dockerfile .`.

## Choose a frontend client

Both modes install the locked client revision with `npm ci`. The development
override keeps the container's modules on a separate volume. To try a locally
built client, place its compatible build output under
`vendor/safrs-jsonapi-client/dist/` (including `index.mjs`) and run the following command.

```bash
USE_LOCAL_SAFRS_JSONAPI_CLIENT=1 docker compose up --build
```

The local client override is optional. The repository ships the fallback
manifest and fixtures. Build output is supplied separately.
