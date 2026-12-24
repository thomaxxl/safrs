# Northwind backend

Run the demo directly against the SAFRS checkout. From this directory,
use Python 3.10 or later and copy the seed database before changing data.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e "../../..[fastapi]" -r requirements.txt
cp data/northwind.sqlite .venv/northwind.sqlite
NORTHWIND_DB_PATH="$PWD/.venv/northwind.sqlite" python run.py
```

The server defaults to FastAPI on `127.0.0.1:5656`. Use `python run.py fastapi
--host 127.0.0.1 --port 5656` to specify the address explicitly. Set
`NORTHWIND_DB_PATH` when running against a writable copy.

| Resource | URL |
| --- | --- |
| Customer collection | <http://127.0.0.1:5656/api/Customer> |
| Interactive documentation | <http://127.0.0.1:5656/docs> |
| OpenAPI | <http://127.0.0.1:5656/openapi.json> |
| Admin schema | <http://127.0.0.1:5656/ui/admin/admin.yaml> |

The [model declarations](src/northwind_backend/models.py) provide the
resources consumed by the [frontend](../frontend/README.md). The FastAPI
adapter uses a separate SQLAlchemy session for each request.
