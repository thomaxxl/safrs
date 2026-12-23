# Client metadata

[metadata.py](../starter/backend/metadata.py) generates `/ui/admin/admin.yaml` on demand. SQLAlchemy supplies column types, nullability and foreign keys. SAFRS supplies public attribute names, collection names and wire types. The generator checks the registered OpenAPI paths and includes only exposed relationship routes.

The [reference file](../starter/reference/admin.yaml) is a test snapshot. Edit the model or generator to change runtime behavior. The frontend consumes the client's own YAML shape directly.

```yaml
api_root: /api/
resources:
  Order:
    type: Order
    user_key: description
    attributes:
      - {name: description, type: str, required: true}
      - {name: customer_id, type: int, required: true}
      - {name: total_cents, type: int, hide_edit: true}
    tab_groups:
      - {name: customer, resource: Customer, direction: toone, fks: [customer_id]}
```

This excerpt omits the other resources and fields. The resource key is the collection segment under the API root. The wire `type` must match the JSON:API document. `user_key` is a display value. `id` remains the identifier. Attributes are an array. The starter omits `hide_edit` fields from both forms. The server must enforce any protected write policy independently.

To refresh the snapshot after model changes, start the app and run from its root

```bash
curl -fsS http://127.0.0.1:5656/ui/admin/admin.yaml -o reference/admin.yaml
```

Compare collection URLs against `/jsonapi.json` and types against real collection responses. The metadata test checks both along with field names and relationship paths.

For to-one relationships, omit `disable_autoload` to inherit the provider default. Set it to a boolean only for a deliberate [loading override](relationships.md#control-automatic-loading).
