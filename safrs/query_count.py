"""Count scoped SQL rows without sorting ordinary unbounded ORM queries."""

from typing import Any

from flask_sqlalchemy.query import Query as FlaskQuery
from sqlalchemy import Column
from sqlalchemy.orm import Query
from sqlalchemy.sql import operators
from sqlalchemy.sql.elements import UnaryExpression


def _column_ordering(expression: Any) -> bool:
    """Keep textual, computed and extension-defined ordering on its old path."""
    while isinstance(expression, UnaryExpression):
        if expression.modifier not in (
            operators.asc_op, operators.desc_op,
            operators.nulls_first_op, operators.nulls_last_op,
        ):
            return False
        expression = expression.element
    return isinstance(expression, Column)


def _entity_query(query: Query) -> bool:
    if not query.is_single_entity:
        return False
    description = query.column_descriptions[0]
    return description["entity"] is not None and description["expr"] is description["entity"]


def count_query_rows(query: Any) -> int:
    """Retain Query.count's SQL-row cardinality, predicates and bind routing.

    The count clone may discard plain column ordering; the original page query
    is never changed. Custom hooks/classes, bounded queries, grouped/distinct
    results, raw statements and non-column ordering keep their original count.
    """
    if (
        type(query) in (Query, FlaskQuery)
        and not query.dispatch.before_compile
        and _entity_query(query)
        and query._statement is None
        and query._limit_clause is None
        and query._offset_clause is None
        and not query._distinct
        and not query._distinct_on
        and not query._group_by_clauses
        and not query._having_criteria
        and query._for_update_arg is None
        and query._order_by_clauses
        and getattr(query.count, "__func__", None) is Query.count
        and getattr(query.order_by, "__func__", None) is Query.order_by
        and all(_column_ordering(term) for term in query._order_by_clauses)
    ):
        query = query.order_by(None)
    return int(query.count())
