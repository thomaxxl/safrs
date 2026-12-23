# SAFRS against JSON:API 1.2

The [1.2 specification](https://jsonapi.org/format/1.2/#status) is a working draft. The original comparison used the text retrieved 2026-12-23 and SAFRS `a53a981`. The table includes the subsequent PATCH corrections. Both adapters return `jsonapi.version = "1.0"`. The version string itself is not counted as a failure. The [version member](https://jsonapi.org/format/1.2/#document-jsonapi-object) describes the implementation's highest supported version.

**Resource PATCH now rejects partial writes.** On both adapters, a missing author returns 404. Changing an author through resource PATCH returns 403. Follow-up GETs confirm that neither the title nor the author changed. Send an attribute-only PATCH for attributes and use the dedicated relationship endpoint for linkage changes. These are separate transactions. The original observation at `a53a981` was HTTP 200 with only the title persisted.

| In-process client | Checks | Passed | Failed |
|---|---:|---:|---:|
| Flask | 48 | 30 | 18 |
| FastAPI | 48 | 28 | 20 |

These counts describe individual probes. Several exercise the same rule. They are not a percentage of the specification implemented.

## Run locally

From the core repository root, use a Python environment with SAFRS, Flask-SQLAlchemy and, for FastAPI, FastAPI and its TestClient dependencies. The local run used Python 3.12, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.48, FastAPI 0.135.1 and HTTPX 0.28.1.

```sh
# In this workspace
. ../projects/multi-db/.venv/bin/activate
export PYTHONPATH="$PWD"
python tests/jsonapi/audit.py flask --report /tmp/flask-jsonapi.json
python tests/jsonapi/audit.py fastapi --report /tmp/fastapi-jsonapi.json
python tests/jsonapi/test_baseline.py -v
```

Add `--strict` to an audit command for exit 1 on any discrepancy. Default mode prints all observations and exits successfully on a completed comparison. JSON rows contain the check key, spec fragment, rule, expected and actual values and pass flag. The regression test compares check counts and failing keys, so a fix also triggers review. Remove a key from the baseline after verifying the fix and update its checklist entry. A passing baseline means the same set of gaps was reproduced.

[app.py](app.py) registers ordinary SAFRS models on a new in-memory SQLite database. Each adapter runs in its own process. No network listener, custom handlers, authorization rules or production data are involved. [audit.py](audit.py) sends requests to generated routes with `application/vnd.api+json`. It reseeds before independent writes. Follow-up GETs intentionally retain the previous write.

| Resource | Collection | Relationship self link | Include path | Seed |
|---|---|---|---|---|
| Book | `/api/books/` | `/api/books/{id}/author` | `author` | 1 and 2 belong to Author 1, 3 has no author |
| Author | `/api/authors/` | `/api/authors/{id}/books` | `books`, `books.author` | 1 has two books, 2 has none |

## Noncompliance checklist

The check keys identify the exact observations in the report. Each link points to the applicable draft section. A relationship may omit linkage when it is not needed. Once it supplies `data`, that value must describe the relationship. A link advertised as relationship `self` carries different semantics from a link to related resources.

| Done | Check keys | Required behavior | Flask observed | FastAPI observed |
|---|---|---|---|---|
| [x] | `replace` | [Replace supplied relationship](https://jsonapi.org/format/1.2/#crud-updating-resource-relationships) together with title or reject the update | 403, unchanged | 403, unchanged |
| [x] | `atomic` | [Preserve title on invalid update](https://jsonapi.org/format/1.2/#crud) | B unchanged | B unchanged |
| [x] | `patch-ref` | [PATCH](https://jsonapi.org/format/1.2/#crud-updating-responses-404) referencing absent Author 99 returns 404 | 404 | 404 |
| [ ] | `create-ref` | [POST](https://jsonapi.org/format/1.2/#crud-creating-responses-404) referencing absent Author 99 returns 404 | 201 | 201 |
| [ ] | `client-id` | [Reject client UUID with 403](https://jsonapi.org/format/1.2/#crud-creating-client-ids) when client IDs are disabled | 201 | 201 |
| [ ] | `create-type` | [POST Author to books returns 409](https://jsonapi.org/format/1.2/#crud-creating-responses-409) | 400 | 400 |
| [ ] | `patch-type`, `patch-id` | [PATCH type or ID conflict returns 409](https://jsonapi.org/format/1.2/#crud-updating-responses-409) | 403, 400 | 400, 400 |
| [ ] | `inline-author`, `inline-books` | [Populated linkage](https://jsonapi.org/format/1.2/#document-resource-object-linkage) identifies Author 1 and Books 1, 2 when emitted without include | null, [] | null, [] |
| [ ] | `self-author`, `self-books` | [GET relationship self](https://jsonapi.org/format/1.2/#fetching-relationships-responses-200) returns identifier objects | Full resources | Full resources |
| [ ] | `self-unassigned` | [Empty to-one self](https://jsonapi.org/format/1.2/#fetching-relationships-responses-200) returns 200 with null data | 404 | 404 |
| [ ] | `fields-title` | [Limit Book fields to title](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) | Extra author | Extra author |
| [ ] | `fields-empty` | [Empty Book fieldset](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) returns no fields | title, author_id, author | title, author_id, author |
| [ ] | `included-fields` | [Limit included Author fields to name](https://jsonapi.org/format/1.2/#fetching-sparse-fieldsets) | Extra books | Extra books |
| [ ] | `accept-charset`, `accept-ext` | [406 for sole invalid Accept](https://jsonapi.org/format/1.2/#content-negotiation-servers) with charset or unsupported extension | 200 both | 200 both |
| [ ] | `post-charset`, `post-ext` | [415 for invalid Content-Type](https://jsonapi.org/format/1.2/#content-negotiation-servers) with charset or unsupported extension | 201 both | 201 both |
| [ ] | `query` | [Unknown reserved parameter](https://jsonapi.org/format/1.2/#query-parameters-custom) `bogus=1` returns 400 | 200 | 200 |
| [ ] | `sort` | [Unsupported sort](https://jsonapi.org/format/1.2/#fetching-sorting) `sort=bogus` returns 400 | Pass, 400 | 200 |
| [ ] | `location` | [201 Location matches resource self](https://jsonapi.org/format/1.2/#crud-creating-responses-201) when both are present | Pass | Location ends in `/4`, self in `/4/` |

## Implementation notes

* Flask and FastAPI both call [validate_patch_relationships](../../safrs/base.py) before updating attributes. Omitted linkage and unchanged authorized identifiers are accepted. Nested POST creation uses a separate path and retains its previous behavior.
* [Shared serialization](../../safrs/base.py#L2095) initializes empty linkage before checking inclusion. Compare the same Book with and without `?include=author`. [FastAPI field parsing](../../safrs/fastapi/api.py#L1954) treats an empty fieldset as unrestricted.
* [FastAPI sorting](../../safrs/fastapi/api.py#L2572) skips unresolved terms. [Creation](../../safrs/fastapi/api.py#L3109) constructs Location separately from the resource link. [SAFRSBase](../../safrs/base.py#L724) disables client-generated IDs by default.

Both adapters passed the tested cases for invalid include paths, empty and shared includes, nested deduplication, descending order, following the next page, missing resource reads, preserving omitted relationships, adding an existing member, removing a nonmember and deleting a book. Passing these examples leaves other inputs unverified.

Scope excludes client obligations, optional extension implementations, profile semantics, deployment middleware, authorization, other database engines and exhaustive document validation. The tests exercise selected server rules and controls. They do not grade recommendations, require a particular filter dialect or assume a fixed relationship URL convention.
