# Backend

[db.py](../starter/backend/db.py) binds one SQLAlchemy session registry and model base to `safrs.DB`. SQLite foreign keys are enabled on each connection. [app.py](../starter/backend/app.py) scopes the session to an ASGI request with a ContextVar, so worker thread changes do not switch sessions. SAFRS handles writes and rollback. Middleware releases the session after the request finishes. Run separate processes for independent apps because the SAFRS binding is global.

## Add a resource

In [models.py](../starter/backend/models.py), above `EXPOSED`, add

```python
class Supplier(SAFRSBase, Base):
    __tablename__ = "Supplier"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    city: Mapped[str]
```

Add `Supplier: "name"` to the `EXPOSED` dictionary. Restart and reload the browser. The key registers the model with `api.expose_object`. The value names the field React-admin displays in references. Check both endpoints.

```bash
curl -fsS http://127.0.0.1:5656/api/Supplier
curl -fsS http://127.0.0.1:5656/ui/admin/admin.yaml
```

This example supports single integer primary keys and ordinary text and integer inputs. Use identical class and table names for the default mapping. Keep internal models outside `EXPOSED` and restrict their relationships on the server. Every exposed model here permits CRUD. Form visibility is not an authorization check.

[seed.py](../starter/backend/seed.py) creates missing tables and populates a new demo. SQLAlchemy `create_all` does not alter existing columns. Use migrations for persistent databases. After intentionally changing the example, update its [snapshot](admin-yaml.md) and fixtures. The metadata test assumes each resource has a sample row.
