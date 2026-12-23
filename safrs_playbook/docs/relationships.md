# Relationships and includes

[models.py](../starter/backend/models.py) defines both sides of each relationship with `back_populates`.

| Parent | Collection | Child attribute | Writable foreign key |
| --- | --- | --- | --- |
| Customer | orders | Order.customer | customer_id |
| Order | lines | OrderLine.order | order_id |
| Product | lines | OrderLine.product | product_id |

The starter sets `autoIncludeToOne: false` on the provider. The order list explicitly requests `customer` to render `customer.name`. The detail page additionally requests `lines` and `lines.product`. The nested product name comes from JSON:API `included`.

```bash
curl -fsS 'http://127.0.0.1:5656/api/Order/1?include=customer,lines,lines.product'
curl -gfsS 'http://127.0.0.1:5656/api/Order/1/lines?page[limit]=1'
```

Use included objects for small sets. An included collection may be truncated. For large sets, read the parent's relationship URL and follow its pagination links. Keep the parent path when requesting the next page. Use a provider lookup by ID for an individual missing record when needed.

For writes, `ReferenceInput` loads choices from the related resource. `SelectInput` converts string JSON:API IDs to the example's integer foreign keys. For string IDs remove the numeric conversion. A nullable reference should submit null when cleared.

The example uses a small choice list. Use a paginated autocomplete with a supported server filter for larger directories. Avoid treating empty linkage on an unexpanded record as proof that no related records exist.

## Control automatic loading

The [client patch](../starter/frontend/safrs-jsonapi-client.patch) supports `autoIncludeToOne` on both provider factories and the query builders. The default is true for existing callers. With false, list, detail and many-reference reads skip implicit to-one includes and the corresponding fallback fetches. Bulk ID reads keep their explicit-only behavior.

| Relationship metadata in admin.yaml | Automatic loading |
| --- | --- |
| Omitted | Inherit the provider default |
| `disable_autoload: true` | Off |
| `disable_autoload: false` | On, even with the global option off |

Explicit includes take priority. For a list that needs only the customer label, use the following query options.

```tsx
<List queryOptions={{ meta: { include: ['customer'] } }}>
  <Datagrid><TextField source="customer.name" /></Datagrid>
</List>
```

Generate exceptions on the relationship in `tab_groups`. Keep the relationship available for navigation. Omit the flag for inherited behavior. Avoid automatically including a parent that duplicates the row or loads a large collection.

Verify the actual request URL and any fallback requests in the browser. Benchmark the same filtered page with and without the extra include. Compare row IDs, displayed attributes and required linkage before comparing elapsed time, SQL statement count and response bytes. A single HTTP request can still trigger one SQL query per row.
