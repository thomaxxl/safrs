# SAFRS + React-admin

A copyable FastAPI, SQLAlchemy and SQLite app with a React-admin client. The backend generates the admin schema from the exposed models and OpenAPI paths. Adding a simple resource requires no new React component.

```bash
# From the safrs_playbook directory in the SAFRS checkout
cd starter
./setup.sh
./run.sh
```

Setup installs this checkout with the FastAPI extra. To build a separate app, follow the [instructions for a standalone copy](docs/quickstart.md#standalone-copy).

Open [the admin](http://127.0.0.1:5173/) and choose **Orders → Office supplies**. The customer is Ada Reed. Two pens and one notebook total 1,100 cents. **Submit order** invokes a SAFRS instance method. Refresh to see the persisted status.

Requires Bash, Git, curl, Python 3.12, Node.js 22.12+ and npm. The example uses synthetic data and has no authentication. Keep it on loopback.

When extending the app, use the [SAFRS API design skill](../skills/safrs-api-design/SKILL.md) to choose between a resource, relationship, computed attribute and RPC. For example, try `$safrs-api-design Review how Order.lines is loaded and how Order.submit should be authorized.`

| Task | Reference |
| --- | --- |
| Install, run, test, change ports | [Quickstart](docs/quickstart.md) |
| Add a SQLAlchemy resource | [Backend](docs/backend.md) |
| Connect React-admin and override a page | [Frontend](docs/frontend.md) |
| Map routes, types and fields | [admin.yaml](docs/admin-yaml.md) |
| Read and write related data | [Relationships](docs/relationships.md) |
| Filter, sort, page and update | [Queries](docs/queries.md) |
| Add computed attributes and RPCs | [Extensions](docs/extensions.md) |
| Display API errors and preserve form values | [Errors](docs/errors.md) |
| Diagnose startup and integration problems | [Troubleshooting](docs/troubleshooting.md) |

The [starter](starter/) is self-contained after setup. Its [API tests](starter/tests/test_api.py) and [browser tests](starter/frontend/tests/smoke.spec.ts) run with disposable databases.
