# Computed values and methods

## Computed field

[Order.total_cents](../starter/backend/models.py) uses `@jsonapi_attr` to expose a sum of quantity times current product price. The instance getter reads the related rows. The SQL expression supports class-level evaluation by SQLAlchemy. Make the field available to the client by adding it to [metadata.py](../starter/backend/metadata.py) with `hide_edit=True`. The starter disables sorting on these fields.

Prices are integer cents. This example recalculates totals when a product price changes. To preserve historical prices, store the unit price on each order line.

## Instance RPC

`Order.submit` uses `@jsonapi_rpc(http_methods=["POST"])`. Inside a React-admin component use the same provider as CRUD.

```tsx
const provider = useDataProvider()
const refresh = useRefresh()
// In the click handler
await provider.execute('Order', { id: order.id, action: 'submit' })
refresh()
```

Equivalent request for a fresh database

```bash
curl -fsS -H 'Content-Type: application/vnd.api+json' \
  -d '{"meta":{"args":{}}}' http://127.0.0.1:5656/api/Order/1/submit
```

The response contains `meta.result.status`. Reload the order to read its saved status. This sample sets a string and demonstrates transport. It does not lock submitted records or implement authorization.
