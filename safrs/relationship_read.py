"""Shared, conservative SQL paths for ordinary relationship reads."""

from typing import Any

from sqlalchemy import and_, event, func, inspect, or_
from sqlalchemy.orm import InstrumentedAttribute, with_parent
from sqlalchemy.orm import Query, Session
from sqlalchemy.orm.interfaces import ONETOMANY
from flask import g, has_request_context, request
from flask_sqlalchemy.query import Query as FlaskQuery

from .config import get_config
from .jsonapi_context import maybe_jsonapi_context

from .tx import current_session


_BATCH_GENERATION = "_safrs_relationship_batch_generation"


@event.listens_for(Session, "after_flush")
@event.listens_for(Session, "after_commit")
@event.listens_for(Session, "after_soft_rollback")
def _invalidate_relationship_batches(session: Any, *_args: Any) -> None:
    # Retain only an integer on the Session; rows and policies stay request-owned.
    if _BATCH_GENERATION in session.info:
        session.info[_BATCH_GENERATION] += 1


@event.listens_for(Session, "do_orm_execute")
def _invalidate_relationship_batches_for_dml(state: Any) -> None:
    if state.is_insert or state.is_update or state.is_delete:
        _invalidate_relationship_batches(state.session)


def relationship_query(parent: Any, relationship: Any) -> Any:
    """Query membership without loading an ordinary mapped collection.

    Special loaders, custom descriptors/collections and pending relationship
    edits retain their existing Python collection semantics. with_parent uses
    the mapping's actual join, including secondary tables and composite keys.
    """
    if getattr(relationship, "lazy", None) not in {"select", "joined", "selectin", "subquery"}:
        return None
    if not relationship.uselist or relationship.collection_class is not None:
        return None
    state = inspect(parent, raiseerr=False)
    if state is None or not state.persistent or state.session is None:
        return None
    attr = getattr(type(parent), relationship.key, None)
    if not isinstance(attr, InstrumentedAttribute) or attr.property is not relationship:
        return None
    if state.attrs[relationship.key].history.has_changes():
        return None
    if state.session.new or state.session.dirty or state.session.deleted:
        return None
    target = relationship.mapper.class_
    query = current_session().query(target).filter(with_parent(parent, attr))
    return query


def intersect_relationship_query(members: Any, filtered: Any) -> Any:
    """Keep the parent constraint when applying a model-wide filter."""
    # Dynamic loaders can add a default ORDER BY. SQLite rejects it inside
    # INTERSECT, even in a count. Only the outer sort orders the page. Leave
    # bounded queries alone since their ordering can affect membership.
    if (
        isinstance(members, Query)
        and members._order_by_clauses
        and members._limit_clause is None
        and members._offset_clause is None
    ):
        members = members.order_by(None)
    return members.intersect(filtered)


def filter_materialized_relationship(relation: Any) -> Any:
    """Batch ordinary homogeneous lists, retaining custom filter call semantics."""
    from inspect import getattr_static
    from .base import SAFRSBase
    from .filtering import uses_builtin_json_filter

    if not isinstance(relation, (list, tuple)):
        return None
    if not relation:
        return []
    model = type(relation[0])
    mapper = inspect(model, raiseerr=False)
    if mapper is None or any(type(item) is not model for item in relation):
        return None
    if any(
        getattr_static(model, name, None) is not getattr_static(SAFRSBase, name)
        for name in ("jsonapi_filter", "_s_check_perm")
    ) or not uses_builtin_json_filter(model) or callable(getattr(model, "filter", None)):
        return None
    states = [inspect(item) for item in relation]
    if any(not state.persistent or state.modified or state.identity_token is not None for state in states):
        return None
    query = model.jsonapi_filter()
    if not isinstance(query, Query) or type(query) not in (Query, FlaskQuery) or query._limit_clause is not None or query._offset_clause is not None:
        return None
    if query.session.new or query.session.dirty or query.session.deleted:
        return None
    columns = [getattr(model, mapper.get_property_by_column(column).key) for column in mapper.primary_key]
    identities = list(dict.fromkeys(state.identity for state in states))
    batch_size = max(1, 200 // len(columns))
    result = set()
    for offset in range(0, len(identities), batch_size):
        batch = identities[offset:offset + batch_size]
        predicate = columns[0].in_([identity[0] for identity in batch]) if len(columns) == 1 else or_(
            *(and_(*(column == value for column, value in zip(columns, identity))) for identity in batch)
        )
        result.update(query.filter(predicate).all())
    return model._s_query_scope(list(result))


def prepare_relationship_batches(data: Any) -> None:
    """Own prefetched rows only for this read response, never on ORM models."""
    ctx = maybe_jsonapi_context()
    if has_request_context():
        reading = request.method in {"GET", "HEAD"}
    else:
        reading = ctx is not None and ctx.is_read_request
    state = {"parents": list(data), "results": {}, "attempted": set()} if (
        reading and isinstance(data, (list, tuple)) and get_config("DYNAMIC_INCLUDE_BATCHING")
    ) else None
    if ctx is not None:
        ctx.relationship_batches = state
    elif has_request_context():
        g._safrs_relationship_batches = state


def _builtin_metadata(model: Any) -> bool:
    from inspect import getattr_static
    from .base import SAFRSBase, model_has_resource_authorization

    return not model_has_resource_authorization(model) and all(
        getattr_static(model, name, None) is getattr_static(SAFRSBase, name)
        for name in ("_s_query_scope", "_s_query", "_s_check_perm", "_s_relationships")
    )


def _batch_models_are_safe(source: Any, target: Any) -> bool:
    ctx = maybe_jsonapi_context()
    if ctx is not None:
        if ctx.authorization_registry is not None:
            return False
        if ctx.resource_authorizer is not None and not {source, target}.issubset(ctx.relationship_batching_safe_models):
            return False
    return _builtin_metadata(source) and _builtin_metadata(target)


def batched_dynamic_relationship(parent: Any, relationship: Any, limit: int, page_offset: int = 0) -> Any:
    """Return (bounded items, exact total) for eligible dynamic collections.

    Two queries per bounded parent batch: grouped totals and a partitioned page.
    Custom policies/scopes/query classes and nontrivial joins use the ordinary
    include path. No collection is marked loaded and no decisions are cached.
    """
    ctx = maybe_jsonapi_context()
    state = ctx.relationship_batches if ctx is not None else (
        getattr(g, "_safrs_relationship_batches", None) if has_request_context() else None
    )
    if (
        state is None or not get_config("DYNAMIC_INCLUDE_BATCHING") or not get_config("ENABLE_RELATIONSHIPS")
        or not isinstance(limit, int) or limit < 0
    ):
        return None
    source, target = type(parent), relationship.mapper.class_
    key = (source, relationship.key)
    result_key = (id(parent), relationship.key, limit, page_offset)
    if result_key in state["results"]:
        session = current_session()
        if (
            not _batch_models_are_safe(source, target) or session.new or session.dirty or session.deleted
            or state["session"] is not inspect(parent).session
            or session.info.get(_BATCH_GENERATION) != state["generation"]
        ):
            return None
        return state["results"].pop(result_key)
    if key in state["attempted"]:
        return None
    state["attempted"].add(key)
    if (
        relationship.lazy != "dynamic" or relationship.direction is not ONETOMANY
        or relationship.secondary is not None
        or not _batch_models_are_safe(source, target)
    ):
        return None
    query_class = relationship.query_class
    if query_class not in (None, Query, FlaskQuery):
        return None
    pairs = list(relationship.local_remote_pairs)
    # Additional join predicates, aliases and joined inheritance need their own
    # plan. Only batch the exact equality joins understood by this implementation.
    if not pairs or not relationship.primaryjoin.compare(and_(*(left == right for left, right in pairs))):
        return None
    mapper = relationship.mapper
    if mapper.inherits is not None or mapper.persist_selectable is not mapper.local_table or any(right.table is not mapper.local_table for _, right in pairs):
        return None
    session = current_session()
    query = session.query(target)
    if type(query) not in (Query, FlaskQuery):
        return None
    dialect = session.get_bind(mapper=mapper).dialect
    version = dialect.server_version_info
    if dialect.name not in {"sqlite", "postgresql", "mysql", "mariadb", "mssql"}:
        return None
    if dialect.name == "sqlite" and (version is None or version < (3, 25)):
        return None
    if dialect.name in {"mysql", "mariadb"} and (version is None or version < ((10, 2) if dialect.name == "mariadb" else (8, 0))):
        return None
    parents = [item for item in state["parents"] if type(item) is source]
    if len(parents) < 2 or not any(item is parent for item in parents):
        return None
    states = [inspect(item) for item in parents]
    if query.session is not inspect(parent).session or any(
        not item.persistent or item.session is not query.session or item.modified or item.identity_token is not None
        for item in states
    ):
        return None
    # Pending changes can alter membership or cause autoflush across batches.
    if session.new or session.dirty or session.deleted:
        return None
    state["session"] = query.session
    state["generation"] = session.info.setdefault(_BATCH_GENERATION, 0)
    local_attrs = [source.__mapper__.get_property_by_column(left).key for left, _ in pairs]
    if any(getattr(item, name) is None for item in parents for name in local_attrs):
        return None
    remote_attrs = [getattr(target, mapper.get_property_by_column(right).key) for _, right in pairs]
    pks = [getattr(target, mapper.get_property_by_column(column).key) for column in mapper.primary_key]
    order = relationship.order_by or tuple(pks)
    batch_size = max(1, 200 // len(pairs))
    results = {}
    for offset in range(0, len(parents), batch_size):
        batch = parents[offset:offset + batch_size]
        identities = {tuple(getattr(item, name) for name in local_attrs) for item in batch}
        predicate = or_(*(and_(*(attr == value for attr, value in zip(remote_attrs, identity))) for identity in identities))
        scoped = query.filter(predicate)
        totals = {tuple(row[:-1]): int(row[-1]) for row in scoped.with_entities(*remote_attrs, func.count()).group_by(*remote_attrs).all()}
        items: dict[Any, list[Any]] = {identity: [] for identity in identities}
        if limit > 0:
            ranked = scoped.with_entities(
                *(attr.label(f"_s_pk_{index}") for index, attr in enumerate(pks)),
                func.row_number().over(partition_by=remote_attrs, order_by=order).label("_s_rank"),
            ).subquery()
            rows = query.join(ranked, and_(*(attr == ranked.c[f"_s_pk_{index}"] for index, attr in enumerate(pks)))).filter(
                ranked.c._s_rank > page_offset, ranked.c._s_rank <= page_offset + limit
            ).order_by(*remote_attrs, ranked.c._s_rank).all()
            for item in rows:
                identity = tuple(getattr(item, attr.key) for attr in remote_attrs)
                items[identity].append(item)
        for item in batch:
            identity = tuple(getattr(item, name) for name in local_attrs)
            results[(id(item), relationship.key, limit, page_offset)] = (items[identity], totals.get(identity, 0))
    state["results"].update(results)
    return state["results"].pop(result_key)
