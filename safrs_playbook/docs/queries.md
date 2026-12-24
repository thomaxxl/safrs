# Queries and mutations

The pinned adapter sends offset pagination. List page 2 with 10 rows per page becomes `page[offset]=10&page[limit]=10`. Descending sort prefixes the field with a minus sign. React-admin uses the filtered total from `meta.count` for its pager.

```bash
base=http://127.0.0.1:5656/api
curl -gfsS "$base/Product?sort=-name&page[offset]=0&page[limit]=1"
curl -gfsS "$base/Product?filter[name]=Pen"
```

With a fresh database the first response has one row and a count of two. The second matches one product. Use named field filters. This client version ignores a generic `filter.q`.

## Create and update

```bash
curl -fsS "$base/Customer" -H 'Content-Type: application/vnd.api+json' \
  -d '{"data":{"type":"Customer","attributes":{"name":"Lin","email":"lin@example.org"}}}'
```

Use the ID returned by the POST in the item URL and the PATCH body. For example, with ID 2

```bash
curl -fsS -X PATCH "$base/Customer/2" -H 'Content-Type: application/vnd.api+json' \
  -d '{"data":{"type":"Customer","id":"2","attributes":{"name":"Linda"}}}'
curl -fsS "$base/Customer/2"
```

DELETE uses the item URL. For a failed request inspect the HTTP status and JSON:API `errors` array. The client prefers each public detail over its title. See [field errors and notifications](errors.md). The tests cover a rejected commit returning 409 with no persisted row.
