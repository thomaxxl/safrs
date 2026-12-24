# SAFRS against JSON:API 1.2

The [1.2 specification](https://jsonapi.org/format/1.2/#status) is a working draft. This comparison uses the text retrieved 2026-12-23 and SAFRS `a53a981`. Both adapters return `jsonapi.version = "1.0"`. The version string itself is not counted as a failure. The [version member](https://jsonapi.org/format/1.2/#document-jsonapi-object) describes the implementation's highest supported version.

## Choose a mode

**Legacy is the default.** It retains permissive negotiation and full resources at relationship self links. Both adapters validate relationship identifiers before updating attributes. Resource PATCH accepts unchanged, authorized linkage. A missing target returns 404 and changed membership returns 403. In either case the attribute changes are rejected as well. Use the relationship URL for membership changes in legacy mode.

**Strict mode** allows a resource PATCH to replace supplied relationships together with attribute changes in one transaction. Both modes enforce relationship permissions.

Set the mode when constructing the API. Choose the example for your adapter.

```python
# Flask
api = SafrsApi(app, app_db=db, jsonapi_mode="strict")

# FastAPI
api = SafrsFastAPI(app, app_db=database, jsonapi_mode="strict")
```

The constructor argument takes precedence over Flask's `app.config["SAFRS_JSONAPI_MODE"]`, then the `SAFRS_JSONAPI_MODE` environment variable, then `legacy`. Only `legacy` and `strict` are accepted. Invalid values raise `ValueError` on construction. Recreate the application to change modes because strict mode registers additional routes. Use `jsonapi_mode="legacy"` to opt an application out of a strict environment default.

## Results by mode

| In-process client | Legacy matches expected behavior | Legacy passes draft checks | Strict passes draft checks |
|---|---:|---:|---:|
| Flask | 56/56 | 31/56 | 56/56 |
| FastAPI | 56/56 | 29/56 | 56/56 |

The audit compares both modes with the same expectations. Compatibility tests separately verify the known differences in legacy mode. The original 48 checks were expanded to 56.

The extra checks cover the related URL, sparse primary data with an include, rollback after a failed create, denied link and unlink operations, linking an existing author on creation, to-many replacement and clearing a to-one. The inline probes now check explicit includes even when default responses omit linkage. The replacement probe requires the writable fixture to persist both changes.

These counts describe selected server behaviors. They do not measure coverage of the entire draft.

## Run locally

From the core repository root, use a Python environment with SAFRS, Flask-SQLAlchemy and, for FastAPI, FastAPI and its TestClient dependencies. The merge checks used Python 3.12, SQLAlchemy 2.1.10 and FastAPI 0.168.4.

```sh
# In this workspace
. ../projects/multi-db/.venv/bin/activate
export PYTHONPATH="$PWD"
for adapter in flask fastapi; do
    python tests/jsonapi/audit.py "$adapter" --mode legacy --report "/tmp/$adapter-legacy.json"
    python tests/jsonapi/audit.py "$adapter" --mode strict --strict --report "/tmp/$adapter-strict.json"
done
python tests/jsonapi/test_baseline.py -v

# Full local suite with pytest and the project test dependencies available
for mode in legacy strict; do
    SAFRS_JSONAPI_MODE="$mode" python -m pytest -q tests/performance tests/jsonapi tests/test*.py
done
```

`--mode` configures the test server. Omit it to use the environment or default. The independent `--strict` flag makes the audit exit 1 on any discrepancy. Without that flag a completed comparison exits successfully even when it reports failures. JSON rows contain the check key, spec fragment, rule, expected and actual values and pass flag. The regression test requires all 56 strict checks to pass and compares the legacy deviations against the expected legacy behavior, including the resource PATCH checks.

[app.py](app.py) registers ordinary SAFRS models on a new in-memory SQLite database. Each adapter runs in its own process. The denial checks temporarily override the target authorization hook. No network listener or production data is involved. [audit.py](audit.py) sends requests to generated routes with `application/vnd.api+json`. It reseeds before independent writes. Follow-up GETs intentionally retain the previous write.

| Resource | Collection | Strict relationship self link | Include path | Seed |
|---|---|---|---|---|
| Book | `/api/books/` | `/api/books/{id}/relationships/author` | `author` | 1 and 2 belong to Author 1, 3 has no author |
| Author | `/api/authors/` | `/api/authors/{id}/relationships/books` | `books`, `books.author` | 1 has two books, 2 has none |

## Resolved checklist and original observations

Checked rows passed on both adapters in strict mode. The final two columns record the original behavior for migration planning. The check keys identify the exact observations in the report. Each link points to the applicable draft section. A relationship may omit linkage when it is not needed. Once it supplies `data`, that value must describe the relationship. A link advertised as relationship `self` carries different semantics from a link to related resources.

| Done | Check keys | Required behavior | Flask before | FastAPI before |
|---|---|---|---|---|
| [x] | `replace` | [Replace supplied relationship](https://jsonapi.org/format/1.2/#crud-updating-resource-relationships) together with title or reject the update | 200, only title changed | 200, only title changed |
| [x] | `atomic` | [Preserve title on invalid update](https://jsonapi.org/format/1.2/#crud) | B became New | B became New |
| [x] | `create-ref`, `patch-ref` | [POST](https://jsonapi.org/format/1.2/#crud-creating-responses-404) and [PATCH](https://jsonapi.org/format/1.2/#crud-updating-responses-404) referencing absent Author 99 return 404 | 201, 200 | 201, 200 |
| [x] | `client-id` | [Reject client UUID with 403](https://jsonapi.org/format/1.2/#crud-creating-client-ids) when client IDs are disabled | 201 | 201 |
| [x] | `create-type` | [POST Author to books returns 409](https://jsonapi.org/format/1.2/#crud-creating-responses-409) | 400 | 400 |
| [x] | `patch-type`, `patch-id` | [PATCH type or ID conflict returns 409](https://jsonapi.org/format/1.2/#crud-updating-responses-409) | 403, 400 | 400, 400 |
| [x] | `inline-author`, `inline-books` | [Populated linkage](https://jsonapi.org/format/1.2/#document-resource-object-linkage) identifies Author 1 and Books 1, 2 when emitted without include | null, [] | null, [] |
| [x] | `self-author`, `self-books` | [GET relationship self](https://jsonapi.org/format/1.2/#fetching-relationships-responses-200) returns identifier objects | Full resources | Full resources |
| [x] | `self-unassigned` | [Empty to-one self](https://jsonapi.org/format/1.2/#fetching-relationships-responses-200) returns 200 with null data | 404 | 404 |
| [x] | `fields-title` | [Limit Book fields to title](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) | Extra author | Extra author |
| [x] | `fields-empty` | [Empty Book fieldset](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) returns no fields | title, author_id, author | title, author_id, author |
| [x] | `included-fields` | [Limit included Author fields to name](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) | Extra books | Extra books |
| [x] | `accept-charset`, `accept-ext` | [406 for sole invalid Accept](https://jsonapi.org/format/1.2/#content-negotiation-servers) with charset or unsupported extension | 200 both | 200 both |
| [x] | `post-charset`, `post-ext` | [415 for invalid Content-Type](https://jsonapi.org/format/1.2/#content-negotiation-servers) with charset or unsupported extension | 201 both | 201 both |
| [x] | `query` | [Unknown reserved parameter](https://jsonapi.org/format/1.2/#query-parameters-custom) `bogus=1` returns 400 | 200 | 200 |
| [x] | `sort` | [Unsupported sort](https://jsonapi.org/format/1.2/#fetching-sorting) `sort=bogus` returns 400 | Pass, 400 | 200 |
| [x] | `location` | [201 Location matches resource self](https://jsonapi.org/format/1.2/#crud-creating-responses-201) when both are present | Pass | Location ends in `/4`, self in `/4/` |

## Migration notes

Check client behavior before enabling strict mode. The following changes apply in strict mode.

* Use `relationships.author.links.related` for full objects. The existing `/api/books/1/author` URL remains available. The new `self` link points to `/api/books/1/relationships/author` for identifiers. An empty to-one returns 200 with null data. Unrequested relationships can omit `data`. Use `include=author` to load it.
* Send only intended changes in PATCH. A supplied relationship now replaces membership. Sending null clears a to-one and an empty array clears a to-many. Omit unchanged relationships. Avoid replaying an entire GET response or a paginated subset. Missing referenced rows fail the request, and permission checks apply to added and removed targets. Nested full-resource POSTs remain a separate SAFRS feature. Mixing identifiers with nested resource writes in one array is rejected.
* List relationship names explicitly in sparse fieldsets. Empty fieldsets suppress all attributes and relationships of that type. A separately requested include can still appear in the compound document.
* Use `application/vnd.api+json` without charset. Remove unsupported extensions. Unknown lowercase query families on resource and relationship routes now return 400. RPC argument parsing is separate. Use supported sort fields and omit client IDs unless enabled.
* Handle 409 for conflicting type or ID, 403 for disabled client IDs and 404 for missing referenced rows. FastAPI now includes the trailing slash on the creation Location header.

See [request validation](../../safrs/jsonapi_protocol.py), [shared model handling](../../safrs/base.py), [Flask resources](../../safrs/jsonapi.py) and [FastAPI routes](../../safrs/fastapi/api.py).

Scope excludes client obligations, optional extension implementations, profile semantics, deployment middleware, exhaustive authorization coverage, other database engines and exhaustive document validation. The tests exercise selected server rules and controls. They do not grade recommendations, require a particular filter dialect or assume a fixed relationship URL convention.
