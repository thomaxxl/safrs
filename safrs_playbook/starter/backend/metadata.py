"""Generate the client-native schema for public, single-key resources."""
import yaml
from sqlalchemy import inspect

from models import EXPOSED, Order


def admin_yaml(paths):
    resources = {}
    for model, label in EXPOSED.items():
        name = model._s_collection_name
        if f"/api/{name}" not in paths:
            raise ValueError(f"Missing collection for {name}")
        mapper = inspect(model)
        fields = []
        for column in mapper.columns:
            if column.primary_key or column.key not in model._s_jsonapi_attrs:
                continue
            fields.append(dict(name=column.key, type=column.type.python_type.__name__,
                               required=not column.nullable and column.default is None,
                               hide_edit=column.info.get("readonly", False)))
        if model is Order:
            fields.append(dict(name="total_cents", type="int", hide_edit=True))
        groups = []
        for rel in mapper.relationships:
            path = f"/api/{name}/{{object_id}}/{rel.key}"
            if rel.mapper.class_ in EXPOSED and path in paths:
                keys = rel.remote_side if rel.uselist else rel.local_columns
                groups.append(dict(name=rel.key, resource=rel.mapper.class_._s_collection_name,
                                   direction="tomany" if rel.uselist else "toone",
                                   fks=sorted(col.key for col in keys)))
        resources[name] = dict(type=model._s_type, user_key=label, attributes=fields, tab_groups=groups)
    return yaml.safe_dump(dict(api_root="/api/", resources=resources), sort_keys=False)
