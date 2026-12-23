# Review a SAFRS design

Use the checks relevant to the change. When editing an application, prefer its existing test client with disposable data and its real authorization setup. For an offline design, give the caller the specific checks that still need to run.

## Trace one client interaction

1. Name the user, operation, public resource type and route. Check the mapper, stable key, relationship cardinality, exposure and allowed verbs. Compare route discovery, documentation and an actual response.
2. Seed a parent with zero children and one with more children than the page size. Include a shared target where the mapping permits it and a record the caller cannot see.
3. Fetch a preview and the independent related page. Match linkage by `(type, id)`. Check nested paths, ordering on equal values, filters, visible counts and following `links.next`. Confirm the parent URL and query options survive pagination.
4. Repeat with a restricted principal. Check direct IDs, links, includes, aggregate totals, field filtering and sorting, RPC output and documentation access. Check that changing an ID or supplying a foreign key cannot exceed the caller's permissions.
5. For writes, verify an allowed change and a denied or invalid one. Inspect persisted state from a fresh session. Check rollback on a missing target or denied response. For membership editing, assert that untouched members on other pages survive.
6. For a new computed field, test its output, invalid input and backing column permissions. For an RPC, test the collection or instance URL, argument validation, denial and response envelope.
7. For a performance concern, compare SQL issued for one parent and a full page. Check relationship loading, bounded includes and expensive getters before changing the public API.

## Assess a proposed custom endpoint

Explain the consumer requirement, the nearest generated route or RPC, and the specific gap. For example, a streamed CSV needs a file response. A paged list of the underlying rows can still use the mapped resource.

For a justified exception, specify the route, method, input and response media types, error behavior, identity and access checks, reuse of row and field restrictions, transaction owner and test cases. Identify the existing API that clients can keep using. Document any compatibility or migration impact in the application's usual format.

For example, build an invoice report from invoices visible to the authenticated caller. Apply their tenant and row restrictions before grouping by account and summing overdue balances. A static view grouped only by account can already incorporate hidden invoices. If visibility varies within an account, scope the source query per caller. Reuse that query for drill-down and the CSV export, with an explicit list of permitted export columns. Add a hidden invoice to a visible account and verify that neither the total nor the CSV changes.
