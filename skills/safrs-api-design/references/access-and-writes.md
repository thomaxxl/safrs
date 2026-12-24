# Authorization and writes

## Check the policy before choosing an operation

Start with the authenticated principal, allowed operations, rows and fields. Derive ownership from verified identity. Check direct ID access and writes even when a collection is scoped.

- **[Flask](https://github.com/thomaxxl/safrs/wiki/HTTP-Method-Decorators)** — use `method_decorators` with lowercase keys. HEAD falls back to GET. An existing-row POST checks POST plus `upsert` or its `patch` fallback. Protect the schema and UI separately with `docs_decorators`.
- **[FastAPI](https://github.com/thomaxxl/safrs/wiki/FastAPI-Authorization)** — use `dependencies` for route-local checks. Put reusable policies in `read_dependencies`, `create_dependencies`, `update_dependencies` and `delete_dependencies`. They cover operations reached indirectly, including included resources and write responses. Use `docs_dependencies` for documentation. Replace Flask-style model decorators.
- **[Rows and fields](https://github.com/thomaxxl/safrs/wiki/Access-Control)** — apply `_s_query_scope(cls, query_or_items)` before counts and pagination. Handle SQL queries and materialized relationship lists. Check `_s_check_instance_access` for `read`, `link`, `unlink` and `cascade_delete`. A denied `response_authorizer(model, instance, request)` can reject the whole document. Use `exclude_attrs`, `exclude_rels`, column permissions and `_s_check_perm` for read and write visibility. Check both ends of a relationship and the foreign key.
- **[AuthorizationRegistry](https://github.com/thomaxxl/safrs/wiki/Authorization-Registry)** — registered models deny by default and require separate row and field grants. Check for a single integer or text primary key. Reads and includes are supported. Rule out relationship mutations involving protected models, nested writes, affected foreign key inputs and RPCs owned by registered models. Do not route around these limits through a setter, another model's RPC or raw SQL. Identify any capability the current policy cannot provide.

## Select the write

Use `Content-Type: application/vnd.api+json`. The [book example](requests.md) assumes ordinary writable models outside the registry. Create a book and use its returned ID in later requests. The examples assume book and user IDs of `"1"`.

```http
POST /api/Books/

{"data":{"type":"Book","attributes":{"title":"Dune"}}}
```

```http
PATCH /api/Books/1/

{"data":{"type":"Book","id":"1","attributes":{"title":"Dune Messiah"}}}
```

For attribute-only PATCH, send changed, writable attributes with matching type and ID. Omit `relationships`. Never replay an entire GET response.

- In legacy mode, resource PATCH checks supplied linkage first. A missing target returns `404` and changed membership returns `403`. Use the relationship URL below for membership changes.
- In strict mode, resource PATCH can replace the supplied relationships and update attributes atomically. Include only intended replacements. A to-many replacement needs every desired member, including those outside the visible page.

Test a missing target and a denied link or unlink. Verify that neither failure persisted an attribute change.

```http
PATCH /api/Books/1/owner

{"data":{"type":"User","id":"1"}}
```

| Intent | Relationship request |
| --- | --- |
| Assign or clear a to-one link | PATCH one identifier or `{"data":null}` where nullable |
| Add one or more members | POST `{"data":[{"type":"Book","id":"1"}]}` to `/api/Users/1/books` |
| Remove specific members | DELETE with a nonempty identifier array in `data` |
| Replace all members | PATCH the complete desired array in `data`. `[]` clears all. Never replace from a filtered, permission-limited or paged subset. |

For a DELETE with a body in FastAPI's `TestClient`, use `client.request("DELETE", url, json=payload, headers={"Content-Type": "application/vnd.api+json"})`. The `delete()` shortcut may reject the `json` argument.

If either end is registered with `AuthorizationRegistry`, SAFRS rejects the relationship mutation even if the route exists. Check ORM cascades and nullable foreign keys before unlinking. A constraint can return `409`. A successful response may be `204` with no body. Re-read membership to confirm.

Flask checks the verb on parent, relationship and target. FastAPI reads require GET on both models. Writes require PATCH on the parent, the requested verb on the target and a writable mapping. Check operation policies on every affected model. FastAPI `relationship_item_mode="hidden"` leaves the optional item GET routable but absent from OpenAPI. `"enabled"` lists it and `"disabled"` removes it. Enforce access regardless of schema visibility.

## Keep the write and response consistent

- Client-supplied IDs are off by default. With `allow_client_generated_ids = True` and default upsert behavior, POST can create (`201`) or update an existing row (`200`). Check update access even when PATCH is disabled. For create-only IDs set `upsert = False` on the model's `SAFRSConfig`. See [HTTP methods](https://github.com/thomaxxl/safrs/wiki/HTTP-Methods).
- A returned resource requires read permission. Check this before promising a write-only workflow. For `@jsonapi_attr`, a getter alone is read-only. A writable field processes parser, validator, then setter. Protect backing columns and check that `write_only=True` inputs cannot leak through other fields.
- Use [`current_session()`](https://github.com/thomaxxl/safrs/wiki/Transactions-and-Sessions) from `safrs`. Flush for generated IDs and let SAFRS commit managed writes after response checks. A tracked write to a concrete model declaring `db_commit = False` makes the application responsible for the whole request transaction.
- Separate HTTP requests commit independently. When changes must succeed together, design one authorized operation with one transaction where supported. Test a late failure against persisted state.

## Define an action precisely

Check the owning model first. The registry rejects RPC calls on registered models even if a method appears in the schema. For [`@jsonapi_rpc`](https://github.com/thomaxxl/safrs/wiki/RPC), place `@classmethod` above the decorator for a collection action (`/api/Users/format_name`). Use an instance method for an action on one record (`/api/Users/1/greeting`). Specify allowed verbs explicitly.

- GET must be safe. Read string arguments from the query, e.g. `?prefix=Hi`. Avoid reserved include, sort, filter, fieldset and paging parameters. The GET body is ignored.
- For POST, send `{"meta":{"args":{"name":"  Ada  "}}}`. With `valid_jsonapi=False`, send a top-level JSON object instead. Match keyword names to the signature and validate values in the method.
- In normal mode, a model or nonempty collection of models goes in `data`. Scalars, ordinary dictionaries and empty lists go in `meta.result`. `None` gives empty `meta`. Return `{"data":[]}` for an explicit empty resource collection. Document-shaped dictionaries receive special handling.
- Authorize the action, its queries, side effects and any values copied into raw results. Inspect generated documentation and test the actual response envelope.
