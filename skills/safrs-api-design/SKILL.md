---
name: safrs-api-design
description: Design, implement, or review SAFRS JSON:API backends on Flask or FastAPI. Use for exposing SQLAlchemy models or views, mapping UI requirements to relationships and includes, choosing computed fields or RPCs, reviewing custom endpoints, and checking SAFRS query, authorization, or write behavior.
---

# SAFRS API design

Start with the records people need to navigate, the operations they need to perform, and who can do each. Keep persisted data accessible through the smallest appropriate set of SAFRS resources and relationships.

## Establish the application contract

1. Check the installed SAFRS version, adapter, JSON:API mode, application factory, API prefix, SQLAlchemy mappings, exposure calls and authorization setup. The examples below target SAFRS 3.3 defaults. Respect overrides and the version the app actually runs.
2. Match each public model to its collection path, JSON:API `type`, ID format, allowed methods and visible fields. For example, `User` mapped to `Users` normally has type `User` and collection `/api/Users/`. Treat the ID as an opaque string. Use `(type, id)` for identity.
3. Compare the route map and generated schema with a representative request when available. Check custom paths and documentation access before concluding a route is missing. For a design-only task, state assumptions and give requests to verify later.

| Adapter | Registration | Default documentation |
| --- | --- | --- |
| [Flask](https://github.com/thomaxxl/safrs/wiki/API-Creation) | Construct `SafrsApi` and call `api.expose_object(Model)` inside the application context | `<prefix>/swagger.json` and UI at `<prefix>/` |
| [FastAPI](https://github.com/thomaxxl/safrs/wiki/Quickstart-FastAPI) (experimental) | Use `SafrsFastAPI` from `safrs.fastapi` with a synchronous `session_factory`, then `api.expose_object(Model)` | `/openapi.json`, `/swagger.json` alias, `/docs` and `/redoc` |

Neither adapter requires or serves `/jsonapi.json` by default. Some applications add their own discovery document.

For [installation](https://github.com/thomaxxl/safrs/wiki/Installation), use `python -m pip install safrs` for Flask or `python -m pip install "safrs[fastapi]"` for both adapters. Declare the extra in FastAPI projects so fresh installs work.

Check `api.jsonapi_mode`. Both adapters default to `legacy`. Passing `jsonapi_mode="strict"` at construction enables selected JSON:API 1.2 draft rules. Check Flask configuration and the `SAFRS_JSONAPI_MODE` environment variable when no argument is supplied. Verify sparse fields, relationship links and writes before changing modes.

## Choose the API shape

| Consumer needs | Prefer |
| --- | --- |
| List, inspect, create or edit records | A mapped `SAFRSBase` model. Expose each public model explicitly and restrict `http_methods`. |
| Filter, sort or drill into report rows | A [mapped view or selectable](https://github.com/thomaxxl/safrs/wiki/Exposing-Existing-Databases) with a stable, unique, non-null key and `http_methods = {"GET"}`. Scope inputs before aggregation so totals cannot reveal hidden rows. |
| See related labels or a small preview | A SQLAlchemy `relationship` and a bounded `include`. Resolve identifiers against `included`. |
| Browse, filter or edit a related collection | The generated relationship URL with its own paging and permissions. A foreign key alone gives clients no navigable relationship. |
| Read or set a value derived from one row | [`@jsonapi_attr`](https://github.com/thomaxxl/safrs/wiki/JSON-encoding-and-decoding). Check visibility, input conversion and query requirements. |
| Run a named action or parameterized calculation | [`@jsonapi_rpc`](https://github.com/thomaxxl/safrs/wiki/RPC) on the relevant instance or collection, where policy permits. Keep ordinary searches in collection filters. |
| Offer a stateless service or a different wire format | Consider [`JABase` on Flask](https://github.com/thomaxxl/safrs/wiki/Instances-without-a-SQLAlchemy-model). For a file stream, session exchange or external protocol, explain which requirement needs a custom route. |

For a proposed `/orders/{id}/customer_summary`, first check whether `Order.customer` and `include=customer&fields[Customer]=name` already satisfy the caller. Use the relationship URL for a tab with thousands of line items. A derived `status_label` can be an attribute, while `cancel` is an action with its own permission and transaction. Preserve existing client contracts when changing a published API.

## Trace a working example

For a FastAPI and React-admin example, see the [SAFRS playbook on the examples page](https://github.com/thomaxxl/safrs/wiki/Examples). In a SAFRS checkout, compare `safrs_playbook/docs/relationships.md` and `safrs_playbook/docs/extensions.md` with `safrs_playbook/starter/backend/models.py`. Trace `Order.lines`, `Order.total_cents` and `Order.submit` from request to response. The starter sets its own OpenAPI path and omits authentication. Use the target app's paths and policies.

## Work through the relevant checks

- **Reads and relationships** — use [requests and queries](references/requests.md) to check paths, include linkage, filters, stable ordering, counts and pagination. Fix a missing mapping, exposure or permission before adding a lookup route. Check [loading behavior](https://github.com/thomaxxl/safrs/wiki/Performance) on representative data.
- **Access and changes** — use [authorization and writes](references/access-and-writes.md) for role or tenant boundaries, registry restrictions, upserts, link changes, transactions and actions. Check this before proposing a mutation or an RPC. **A to-many relationship PATCH replaces the whole collection. Never submit a partial page.**
- **Review and verification** — use the relevant parts of the [review checklist](references/review.md) to test the design or explain a genuine exception. Use isolated fixtures for writes.

Give the user the concrete mapping, request or code change they need. Identify any missing evidence, especially when only a schema or source was available. Distinguish observed results from proposed checks.
