# SAFRS 3.3.0 release notes

This 3.3.0 candidate describes changes since [SAFRS 3.2.0 on PyPI](https://pypi.org/project/safrs/3.2.0/).
See the [source inventory](docs/changes-3.2.0-to-3.3.0.md) for the corresponding changes.

**Testing before publication.** Build from the [candidate source](https://github.com/thomaxxl/safrs/tree/7935b196def5dde209bfa725b142cf3e7f23ed23)
to test the fixes below. The original GitHub tag at `00d213a` lacks the legacy
`JSONType` reader. TestPyPI `3.3.0` includes that reader but predates strict mode
and optional FastAPI installation. TestPyPI `3.3.0rc1` predates the following three fixes.

> **Before upgrading** — SAFRS 3.3.0 reads supported 3.2.0 `JSONType` rows
> in place. Upgrade all readers before allowing 3.3.0 writes because 3.2.0
> cannot read the new UTF-8 JSON format. Review the [storage limits](#jsontype-upgrades)
> and [upgrade checklist](#changed-defaults-and-upgrade-checklist).

## Highlights

- Flask is included by default. FastAPI applications should declare `safrs[fastapi]`.
- Both adapters now offer opt-in strict JSON:API behavior and atomic relationship replacement.
- Explicit cross-resource authorization, query scoping and optional SQL-backed
  row/field grants on both adapters.
- Request-bound FastAPI SQLAlchemy sessions and commit-before-success handling.
- Compatibility with SQLAlchemy 2.1.10 and FastAPI 0.168.4, with regression
  coverage for SQLAlchemy 2.0.48 and FastAPI 0.136.3.
- Read existing `JSONType` values without running a pickle loader. New writes
  use UTF-8 JSON.
- Safer computed attributes, shared RPC contracts and richer generated schemas.
- Bounded request complexity, stricter filters and safer diagnostics.
- Relationship loading, scoped counts, nested include pagination and page-link fixes.
- Expanded regression, performance, JSON:API audit and isolated fuzz tooling.

## Contributors

Thank you to everyone who helped improve SAFRS 3.3.0.

- [@EQSTLab](https://github.com/EQSTLab) reported an issue with how the
  experimental FastAPI adapter handles relationships.
- [@basil-k-aji-dev](https://github.com/basil-k-aji-dev) contributed fixes for
  [Boolean parsing](https://github.com/thomaxxl/safrs/pull/205),
  [enum serialization](https://github.com/thomaxxl/safrs/pull/206) and
  [descending sort on custom primary keys](https://github.com/thomaxxl/safrs/pull/207).
- [@alejandromyto](https://github.com/alejandromyto) reported that SAFRS
  [silently replaced invalid dates and timestamps with the current date or time](https://github.com/thomaxxl/safrs/issues/196).
- [@thomaxxl](https://github.com/thomaxxl) implemented strict JSON:API mode
  and atomic relationship updates across both adapters.

## Boolean writes, enum responses and descending sort

- [#205](https://github.com/thomaxxl/safrs/pull/205) — For Boolean columns on both
  adapters, prefer JSON `true` and `false`. POST and PATCH also accept the strings
  `"true"`, `"1"`, `"yes"` and `"on"` as true, and `"false"`, `"0"`, `"no"` and
  `"off"` as false, regardless of case. Previously, any nonempty string could
  become true. Other strings now return HTTP 400 and the write is rolled back.
  Review existing values if clients previously sent strings for these fields.
- [#206](https://github.com/thomaxxl/safrs/pull/206) — Flask and FastAPI serialize
  Python enum members using their `.value`. For example, a member with value
  `"r"` returns `"r"`, and an integer value stays a number. This fixes responses
  that previously contained an encoder error. Bracket filters still receive text,
  so integer-valued enums can reject a filter such as `filter[level]=3`.
- [#207](https://github.com/thomaxxl/safrs/pull/207) — Flask now applies
  `sort=-id` before pagination when a single primary key has a different name,
  such as `row_no`. Collections already loaded into a Python list continue to
  sort in memory, even when the column cannot build a SQL descending expression.

## Choose an installation

| Application | PyPI after publication | Editable checkout |
| --- | --- | --- |
| Flask | `python -m pip install safrs` | `python -m pip install -e .` |
| FastAPI or both adapters | `python -m pip install "safrs[fastapi]"` | `python -m pip install -e ".[fastapi]"` |

**Upgrading a FastAPI application** — replace `safrs` with `safrs[fastapi]` in your
dependency declarations, keeping the desired version constraint after the extra.
Regenerate lockfiles and rebuild deployment images. Existing environments can retain
FastAPI from a previous install and hide a missing dependency declaration.
Importing `safrs.fastapi` without FastAPI now reports the install command.

The `flask` extra remains available for compatibility. The `fastapi`, `all`, `dev`
and `test` extras include both adapters. The root `requirements.txt` installs the local project
with its default dependencies. Use `python -m pip install ".[fastapi]"` for FastAPI examples.

**Older Flask type hints** — SAFRS still requires `Flask-SQLAlchemy>=3.1.1`.
Flask-SQLAlchemy [renamed BaseQuery to Query in 3.0](https://flask-sqlalchemy.palletsprojects.com/en/stable/api/#flask_sqlalchemy.query.Query).
If a module imports `BaseQuery` solely for an ordinary query annotation, use
`from sqlalchemy.orm import Query as BaseQuery`. For Flask-specific query methods,
import `Query` from `flask_sqlalchemy.query` on Flask-SQLAlchemy 3.x.

## SQLAlchemy and FastAPI compatibility

- **SQLAlchemy** — SAFRS imports on 2.1.10 using the public `AppenderQuery`
  API for dynamic relationship counts. Custom count and limit hooks still run.
  Custom column types without a concrete Python type now behave consistently
  across 2.0 and 2.1 during parsing, filtering, ID generation and schema
  generation. Authorization still rejects unsupported primary-key types.
- **FastAPI** — Explicit policies recognize sync and async dependencies,
  generators and OAuth scopes across both tested versions. Overrides retain
  their scopes. Policy generators share the request's cancellation scope on
  0.168.4, so cleanup can reject a write before commit and trigger rollback.
  Route tests also check dependencies on nested routers.
- The base package requires `SQLAlchemy>=2.0.48`. The FastAPI extra adds `fastapi[standard]>=0.135.1`.
  The Python 3.12 test matrix pairs FastAPI 0.136.3 and 0.168.4 with SQLAlchemy
  2.0.48 and 2.1.10. The [installation tests](tests/check_install.py) use fresh
  environments to check the default install and the FastAPI extra.

## JSON:API modes and client migration

Existing applications start in **legacy** mode. To opt in, set
`jsonapi_mode="strict"` on `SafrsApi` or `SafrsFastAPI` at construction.
The argument overrides Flask's `SAFRS_JSONAPI_MODE` configuration, which
overrides the environment variable of the same name. Restart the application
after changing modes.

| Behavior | Legacy | Strict |
| --- | --- | --- |
| Relationship self links | Full records | Identifiers. Follow `links.related` for full records |
| Unloaded relationships | Inline data can look empty | Linkage can be omitted until requested |
| Resource PATCH | Changing membership returns 403. Use a relationship URL | Supplied linkage replaces membership atomically with attributes |
| Sparse fields | Relationship entries may remain | Include relationship names explicitly for linkage. Empty fieldsets omit both attributes and relationships |
| Requests | More permissive | Checks media types, unknown reserved parameters, sort fields and identity conflicts |

**Review update payloads before switching.** Omit relationships to preserve
membership. Send `null` to clear a to-one and `[]` to clear a to-many. Sending one
page of IDs as a replacement can unlink other records. A missing target fails
with 404 in either mode and rejects the accompanying attribute changes. Link
and unlink authorization still apply.

Strict mode covers [selected JSON:API 1.2 draft checks](tests/jsonapi/README.md).
The version member remains `1.0`. See [client compatibility](https://github.com/thomaxxl/safrs/wiki/Compatibility).

## Authorization and request boundaries

- Reevaluate field permissions per request and on initialized instances; avoid
  caching caller-dependent visibility across requests. Check related target rows
  during traversal, includes, relationship writes, nested writes and cascade deletes.
- Intersect relationship, parent and target HTTP-method restrictions. Enforce
  target create/update/delete restrictions on nested operations and cascades.
- Apply read authorization before returning POST/PATCH representations; denial
  rolls the request's write back. Authorize existing-row POST upserts as updates,
  and new rows as creates. Lookup/insert races fail with 409 rather than updating
  a row inserted by another request.
- Flask HEAD inherits GET authorization unless explicitly configured otherwise.
  Deduplicate decorators by identity while preserving order. Disabled methods
  return 405.
- FastAPI uses native route `dependencies` for route-local work and explicit
  `read_dependencies`, `create_dependencies`, `update_dependencies`,
  `delete_dependencies` and `response_authorizer` for cross-resource policies.
  Model `custom_decorators` are unsupported on this adapter; migrate to dependencies.
- Explicit FastAPI policies support nested dependencies, Security scopes,
  overrides, sync/async generators and request-local caching. Policies receive
  the original request; authorization cleanup completes before automatic commit.
- Add `_s_query_scope(query_or_items)` and `_s_check_instance_access(action)`.
  Apply scope before ordering, counts and pagination. Unscoped object-policy
  fallback scans are bounded and reject denied documents.
- Add `docs_decorators` for Flask and `docs_dependencies` for FastAPI, covering
  documentation/schema routes even in DEBUG. Warn when protected resources have
  public documentation. Built-in schema examples and sample IDs use static
  metadata rather than reading database rows.
- Isolate Flask configuration, operation IDs, exposed schema resources and
  reachable Swagger definitions per application/API. Bind application databases
  to runtime contexts on both adapters; add `api.runtime_context()` for scripts.
- Redact framework diagnostics independently of logger level: avoid echoing
  submitted values, SQL/parameters, arbitrary exception text and documentation
  contents in affected client/log paths; retain exception causes.

See [security hardening](docs/security-hardening.md) and
[FastAPI authorization/session guidance](docs/fastapi-security.md).

## Optional authorization registry

- Export `AuthContext`, `AuthorizationRegistry` and `authorization_safe`.
  Applications supply identity through Flask `principal_provider` or FastAPI
  `principal_dependency`, paired with `authorization=`.
- Registered models use default-deny, allow-only grants. Resource and field
  grants are separate gates; user/group grants combine by union within scope.
  SQL predicates restrict rows before filters, ordering, counts and pagination.
- Check already-loaded objects against SQL grants. Do not evaluate unreadable
  scalar getters. Missing/unreadable single resources share 404 behavior.
- Provide trusted grant/revoke helpers and transactional `after_create`
  bootstrapping. Helpers do not commit. Registration declares the grant table
  in application metadata without executing DDL; deploy an application migration.
- Initial support is restricted to single integer/text primary keys. Protected
  models reject unsupported relationship mutations, nested writes, affected
  foreign-key writes, cross-row deletes and owned RPCs. See the complete
  [registry contract and limitations](docs/authorization-registry.md).

## Filtering and sorting

- Share collection filtering between adapters. Reject malformed filter names,
  JSON, clauses, operators, group structures, empty CSV values, invalid typed
  values and non-array membership operands rather than ignoring invalid input.
- Use one readable/filterable field resolver across bracket filters, JSON
  filters, sorting and built-in search helpers. Unknown, unreadable,
  non-filterable and computed fields do not become queryable through filters.
- Export `@jsonapi_filter_fields(...)`: custom `filter` and `_s_filter` hooks
  must declare every inspected resource field. Undeclared hooks are rejected;
  use an empty declaration for a hook that inspects no resource fields.
- Enforce field-read policy on custom filter results. Reject non-ID sorting
  when row-dependent field visibility would disclose protected values.
- Existing grouped AND/OR/NOT and legacy filter modes remain; dotted relationship
  filtering remains unsupported. See [filtering](docs/filtering.md).

## Writes, parsing and storage

- Both adapters validate relationship identifiers and read access before modifying
  attributes. In legacy mode, unchanged authorized linkage is accepted. Requests
  sent to separate relationship and resource URLs commit independently.
- Preserve JSON:API write contracts: reject mismatched PATCH IDs, distinguish
  create from existing-row upsert status (201/200), and roll back denied writes.
  Flask create Location points to the resource instance. Flask rejects POST to
  an instance and POST on a to-one relationship with 405; use relationship PATCH.
- Reject invalid Date/DateTime/Time values with validation errors instead of
  substituting current/default values. FastAPI uses the shared SAFRS attribute
  parser and computed-attribute hooks. DateTime accepts a space separator;
  values such as `2024-02-29T01:02:03` now fail with 400.

### JSONType upgrades

SAFRS 3.2.0 used SQLAlchemy's `PickleType` to store Python values in BLOB
columns. Version 3.3.0 reads both legacy data and UTF-8 JSON in the same column.
Reads leave stored bytes untouched. Inserts and explicit writes to the column
store UTF-8 JSON. SQL NULL remains SQL NULL.

The legacy reader accepts JSON values encoded with standard pickle protocols
0–5, including nested lists and dictionaries with string keys. It disassembles
the bytes and accepts only data operations. It never imports classes from the
payload, calls reducers or runs a pickle loader. Unsupported objects, cycles,
non-finite numbers and malformed records raise `ValueError`.

Legacy inputs are limited to 16 MiB, 100 levels of nesting, 1,000,000 operations
and 14,280 bits per integer. Expanded values also have a 1,000,000-node limit
and a shared budget of 16,777,216 string characters and estimated integer digits.
Repeated references count toward those budgets. These limits apply only to
the legacy reader.

Back up the database and test reads on a copy before upgrading. Check for
custom picklers, non-JSON values and rows above the limits. No bulk rewrite
is needed for supported rows. Stop 3.2.0 readers before enabling 3.3.0 writes
and plan for data recovery if you need to roll back after writes begin.

An SQLite upgrade test used 112 synthetic rows written by SAFRS 3.2.0 with
its default settings and explicit protocols 0–5. It verified values and types,
unchanged bytes after reads, and UTF-8 JSON on explicit updates.

## Computed attributes and RPCs

- Support `@jsonapi_attr` with metadata keyword arguments as well as bare
  decoration. Preserve metadata when copying descriptors and across inherited
  getters/setters; honor normal MRO shadowing.
- Getter-only and `read_only=True` attributes are read-only; invalid request
  writes fail validation and direct assignment raises `AttributeError`.
  `write_only=True` attributes are accepted in request schemas but omitted from
  serialization. Optional `parser`/`validator` hooks run before setters;
  setter TypeError/ValueError become client validation errors.
- Share RPC argument binding and response normalization across adapters. GET
  reads query arguments and ignores its body; JSON:API body methods read
  `meta.args`; `valid_jsonapi=False` reads a raw JSON object. Reserved transport
  parameters are not forwarded as RPC keyword arguments. Malformed envelopes
  and invalid call signatures become validation errors.
- Normalize resource results under `data`, scalar results under `meta.result`,
  and None under empty `meta`; preserve JSON:API document handling and raw mode.
  Authorize recognizable model resources in RPC results.
- Resolve RPC descriptors without evaluating unrelated computed properties.
  Improve GET query parameter docs, media types, request/success schemas and
  Python default alignment; avoid mutating shared RPC documentation metadata
  or exposing Flask GET callable defaults as examples.

## FastAPI sessions, errors and schemas

- Add synchronous `session_factory` and public `current_session()`. A factory
  supplies a fresh request session used across SAFRS ORM, dependency, RPC and
  transaction paths. Expired copied contexts fail rather than reusing a closed
  session. Direct `safrs.DB.session` references retain legacy global behavior.
- Commit tracked writes before returning HTTP success. A concrete written
  model's `db_commit=False` disables automatic commit for the request; remaining
  work rolls back unless its owner commits. `cleanup_session=False` leaves
  close/remove responsibility with the host.
- Add configured expected-validation exception mapping and an
  `exception_handlers` mapping choosing the closest matching exception class.
  Custom synchronous handlers return safe HTTP exceptions, including for
  errors reaching the commit handler.
- Separate request/response attribute and relationship schemas. Document
  writable computed attributes, readOnly/writeOnly flags, descriptions, defaults
  and formats; infer computed types from annotations or Swagger metadata.
- Add typed included-resource unions where configured, richer JSON:API error
  objects, relationship-specific links, and tag/Swagger UI metadata coverage.
  Fix Flask float/example mapping without discarding sibling schema properties.

## Pagination, relationships and performance

- In strict mode both adapters report the full filtered, authorized membership
  in `meta.count` and `meta.total` for related records and relationship identifiers,
  even on an empty page. Use `len(data)` for the number of records on the page.
  Legacy Flask retains page-length metadata for ordinary list relationships.
  Dynamic relationships and FastAPI continue to report the full total.
- Fix SQLite pagination of ordered dynamic relationships by keeping loader
  ordering out of the membership intersection used to count and fetch pages.
- Fix first/previous/next/last links, exact page-boundary behavior, URL encoding
  and preservation of query options. Following a numbered-page link uses
  offset/limit. Related links retain their parent relationship URL.
- Honor Flask named relationship number/size pagination and explicit offset/limit
  precedence. Malformed/nonpositive numbered inputs fall back to the first
  page without losing a valid limit. Page nested to-many includes per parent.
- Restore eager loading for includes. Add server-owned
  `RELATIONSHIP_LOAD_STRATEGY`: `joined` (default), `selectin`, or `auto`
  (joined to-one, select-in to-many), with special-loader/dialect fallbacks.
- Batch eligible Flask relationship-list filtering, query relationship pages
  before materialization, and avoid redundant dynamic-include counts.
- Enable conservative root-page dynamic one-to-many include batching by default
  with `DYNAMIC_INCLUDE_BATCHING=True`. Grouped totals and window queries apply
  each parent's page independently. Custom policies/scopes, unsupported query
  shapes/dialects and other ineligible cases retain prior paths. Pending edits
  and transaction changes invalidate request-local prefetched data.
- Remove ordinary ordering from eligible count-query clones while preserving
  scoped predicates, SQL-row count semantics and the sorted page query. Custom,
  limited, distinct/grouped, locking and other unsupported shapes fall back.
- Reduce built-in serialization expression-proxy allocations while preserving
  permission callbacks, field order and application override behavior.
- Add request CPU/wall, SQL/count, ORM-load and allocation telemetry fixtures.
  [Performance notes](docs/performance.md) contain historical SQLite experiments
  and qualifications; they are not current production speed guarantees.

## Changed defaults and upgrade checklist

`DEFAULT_PAGE_LIMIT` remains 250. `MAX_PAGE_LIMIT` drops from **100000 to 1000**.
New request-complexity defaults are:

| Setting | Default |
| --- | ---: |
| `MAX_BULK_ITEMS` | 1000 |
| `MAX_INCLUDE_DEPTH` | 5 |
| `MAX_INCLUDE_PATHS` | 25 |
| `MAX_INCLUDED_RESOURCES` | 1000 |
| `MAX_FILTER_LENGTH` | 16384 |
| `MAX_FILTER_DEPTH` | 10 |
| `MAX_FILTER_CLAUSES` | 100 |
| `MAX_FILTER_VALUES` | 1000 |
| `MAX_BRACKET_FILTERS` | 25 |
| `MAX_SORT_TERMS` | 10 |
| `MAX_AUTHORIZATION_SCAN` | 10000 |
| `MAX_REQUEST_BODY_BYTES` | 1048576 |
| `MAX_JSON_DEPTH` | 20 |
| `MAX_REQUEST_RESOURCES` | 2000 |

Flask snapshots configuration per app and supplies a body-size limit when
`MAX_CONTENT_LENGTH` is unset. Configure Flask through `app.config`; configure
standalone FastAPI SAFRS defaults before constructing the adapter.

Before upgrading, review custom filter declarations, FastAPI decorator/policy
usage, row scopes, POST-upsert permissions, returned-write read permissions,
computed setters, date formats, large pages/documents, JSONType storage and
clients that change relationships through resource PATCH. Regenerate clients
where schema or RPC response changes affect them. The wheel retains the Python
requirement `>=3.10,<4`.

## Examples, packaging and known limits

- The [Northwind demo](examples/docker_fastapi_demo/README.md) builds from the
  repository root and installs this checkout with FastAPI. It replaces the former
  3.1.7 copy, updates frontend dependencies and binds the demo to loopback by default.
- The [playbook](safrs_playbook/README.md) uses the current checkout or an explicit
  source or wheel. Its React-admin starter maps validation errors to form fields
  and preserves failed edits. The [API design skill](skills/safrs-api-design/SKILL.md)
  includes guidance for access checks and relationship updates.
- Package metadata now comes from `pyproject.toml`, using the same version as
  `safrs.__version__`. The `test` extra installs the regression dependencies.
  The `dev` extra also includes build, documentation and lint tools.
- [Tests](tests/Readme.md) cover both adapters, request isolation, permissions,
  data upgrades, query budgets and [stateful fuzzing](fuzz/README.md).
- FastAPI remains experimental. Structurally invalid bodies may return 422 on
  FastAPI and 400 on Flask. In legacy mode, handling of unknown sort fields and
  the trailing slash on creation links can differ between adapters.
