from typing import Any, cast
# JSON:API response formatting functions:
# - filtering (https://jsonapi.org/format/#fetching-filtering)
# - sorting (https://jsonapi.org/format/#fetching-sorting)
# - pagination (https://jsonapi.org/format/#fetching-pagination)
#
# Response formatting follows filter -> sort -> paginate
#
import sqlalchemy
import sqlalchemy.orm.dynamic
import sqlalchemy.orm.collections
import safrs
from flask import request
from .jsonapi_attr import is_jsonapi_attr
from .errors import ValidationError, GenericError
from .filtering import get_filterable_attribute, has_custom_instance_permission_check
from .config import get_config, get_request_param
from .jsonapi_context import maybe_jsonapi_context
from .relationship_read import filter_materialized_relationship, prepare_relationship_batches
from .query_count import count_query_rows


def jsonapi_filter_list(relation: Any) -> Any:
    """
    :param relation: InstrumentedList
    :return: list of instances filtered using the jsonapi filters in the url query args

    Called when filtering a relationship collection
    """
    batched = filter_materialized_relationship(relation)
    if batched is not None:
        return batched
    result = set()
    for instance in relation:
        if not hasattr(instance, "id_type"):
            # item is not a SAFRSBase instance
            result.add(instance)
            continue
        filter_query = instance.__class__.jsonapi_filter()
        if isinstance(filter_query, list):
            if any(item is instance for item in filter_query):
                result.add(instance)
            continue
        pks = {col.name: getattr(instance, col.name) for col in instance.id_type.columns}
        result.update(filter_query.filter_by(**pks).all())  # this should only contain zero or one items
    items = list(result)
    target_model = next((item.__class__ for item in items if hasattr(item, "_s_query_scope")), None)
    return target_model._s_query_scope(items) if target_model is not None else items


def jsonapi_filter_query(object_query: Any, safrs_object: Any) -> Any:
    """
    :param object_query: query to be filtered (lazy='dynamic' relationships AppenderBaseQuery)
    :param safrs_object: sqla object to be queried
    :return: sqla query object

    Called when filtering a relationship query
    """
    filter_query = safrs_object.jsonapi_filter()
    if isinstance(filter_query, list):
        allowed = {id(item) for item in filter_query}
        return [item for item in object_query.all() if id(item) in allowed]
    result = object_query.intersect(filter_query)
    return safrs_object._s_query_scope(result)


def jsonapi_sort(object_query: Any, safrs_object: Any) -> Any:
    """
    http://jsonapi.org/format/#fetching-sorting
    sort by csv sort= values
    :param object_query: sqla query object
    :param safrs_object: SAFRSObject
    :return: sqla query object
    """
    sort_attrs = request.args.get("sort", "") or "id"
    sort_terms = sort_attrs.split(",")
    max_sort_terms = int(get_config("MAX_SORT_TERMS") or 0)
    if max_sort_terms > 0 and len(sort_terms) > max_sort_terms:
        raise ValidationError(f"Too many sort terms (maximum {max_sort_terms})")

    for sort_attr in sort_terms:
        reverse = sort_attr.startswith("-")
        if reverse:
            # if the sort column starts with - , then we want to do a reverse sort
            # The sort order for each sort field MUST be ascending unless it is prefixed
            # with a minus, in which case it MUST be descending.
            sort_attr = sort_attr[1:]
            attr = getattr(safrs_object, sort_attr, None)
            if attr is not None and hasattr(attr, "desc"):
                attr = attr.desc()
        else:
            attr = getattr(safrs_object, sort_attr, None)
        if sort_attr != "id":
            if get_filterable_attribute(safrs_object, sort_attr) is None:
                raise ValidationError(f"Sorting by '{sort_attr}' is not allowed")
            if has_custom_instance_permission_check(safrs_object):
                # A SQL ORDER BY would expose a field hidden on only some
                # rows.  Reject ambiguous row-dependent visibility instead.
                raise ValidationError(
                    f"Sorting by '{sort_attr}' is not allowed with row-dependent field permissions"
                )
        if sort_attr == "id":
            if attr is None:
                if safrs_object.id_type.primary_keys:
                    attr = getattr(safrs_object, safrs_object.id_type.primary_keys[0], None)  # todo: composite keys edge case
                    if attr is not None:  # might be the case if pk is unicode
                        sort_attr = attr.name
                else:
                    continue
        elif attr is None or sort_attr not in safrs_object._s_jsonapi_attrs:
            safrs.log.debug(f"{safrs_object} has no attribute {sort_attr} in {safrs_object._s_jsonapi_attrs}")
            continue
        if isinstance(object_query, (list, sqlalchemy.orm.collections.InstrumentedList)):
            object_query = sorted(
                list(object_query), key=lambda obj: (getattr(obj, sort_attr, None) is None, getattr(obj, sort_attr, None)), reverse=reverse
            )
        elif is_jsonapi_attr(attr):
            # to do: implement sorting for jsonapi_attr
            safrs.log.debug(f"sorting not implemented for {attr}")
        elif hasattr(object_query, "order_by"):
            try:
                # This may fail on non-sqla objects, eg. properties
                object_query = object_query.order_by(attr)
            except sqlalchemy.exc.ArgumentError as exc:
                safrs.log.warning("Sort failed for %s.%s (%s)", safrs_object, sort_attr, type(exc).__name__)
            except Exception as exc:
                safrs.log.warning("Sort failed for %s.%s (%s)", safrs_object, sort_attr, type(exc).__name__)

    return object_query


def _paginate_link(base_url: str, count: int, limit: int) -> str:
    ignore_args = "page[offset]", "page[limit]"
    ctx = maybe_jsonapi_context()
    if ctx is not None:
        source_items = ctx.query_multi_items()
    else:
        source_items = [(str(key), str(value)) for key, value in request.args.items()]
    params = [f"{k}={v}" for k, v in source_items if k not in ignore_args]
    params.append(f"page[offset]={count}&page[limit]={limit}")
    return base_url + "?" + "&".join(params)


def _pagination_args() -> tuple[int, int]:
    ctx = maybe_jsonapi_context()
    if ctx is not None:
        page_offset = int(ctx.get_page_offset())
        limit = int(ctx.get_page_limit())
    else:
        try:
            page_offset = int(get_request_param("page_offset"))
            limit = int(get_request_param("page_limit", get_config("DEFAULT_PAGE_LIMIT")))
        except ValueError as exc:
            raise ValidationError("Pagination Value Error") from exc

    max_page_limit = cast(int, get_config("MAX_PAGE_LIMIT"))
    max_page_offset = cast(int, get_config("MAX_PAGE_OFFSET"))
    if limit <= 0:
        limit = 1
    if limit > max_page_limit:
        limit = max_page_limit
    if page_offset <= 0:
        page_offset = 0
    if page_offset > max_page_offset:
        page_offset = max_page_offset
    return page_offset, limit


def _pagination_count(object_query: Any, safrs_object: Any) -> int:
    if isinstance(object_query, (list, tuple, set, dict, sqlalchemy.orm.collections.InstrumentedList)):
        return len(object_query)
    count = getattr(object_query, "count", None)
    if callable(count):
        return count_query_rows(object_query)
    try:
        return len(object_query)
    except (TypeError, AttributeError):
        # Never substitute a model-wide count for an unknown result shape:
        # doing so can disclose rows excluded by an authorization scope.
        return 0


def _pagination_links(page_offset: int, limit: int, count: int, base_url: str) -> dict[str, str]:
    page_base = int(page_offset / limit) * limit
    first_args = (0, limit)
    last_args = (int(int(count / limit) * limit), limit)
    self_args = (page_base if page_base <= last_args[0] else last_args[0], limit)
    next_args = (page_offset + limit, limit) if page_offset + limit <= last_args[0] else last_args
    prev_args = (page_offset - limit, limit) if page_offset > limit else first_args
    links = {
        "first": _paginate_link(base_url, *first_args),
        "self": _paginate_link(base_url, page_offset, limit),
        "last": _paginate_link(base_url, *last_args),
        "prev": _paginate_link(base_url, *prev_args),
        "next": _paginate_link(base_url, *next_args),
    }
    if last_args == self_args:
        del links["last"]
    if first_args == self_args:
        del links["first"]
    if next_args == last_args:
        del links["next"]
    if prev_args == first_args:
        del links["prev"]
    return links


def _paginate_instances(object_query: Any, page_offset: int, limit: int, safrs_object: Any) -> Any:
    if isinstance(object_query, (list, sqlalchemy.orm.collections.InstrumentedList)):
        return object_query[page_offset : page_offset + limit]
    if isinstance(object_query, dict):
        return object_query
    if not hasattr(object_query, "offset"):
        return []

    try:
        return object_query.offset(page_offset).limit(limit).all()
    except OverflowError as exc:
        raise ValidationError("Pagination Overflow Error") from exc
    except sqlalchemy.exc.CompileError as exc:  # pragma: no cover
        safrs.log.warning("Invalid sort parameter (%s)", type(exc).__name__)
        if "MSSQL requires an order_by" in str(exc) and safrs_object and safrs_object.id_type.primary_keys:
            pk = safrs_object.id_type.primary_keys[0]
            return object_query.order_by(getattr(safrs_object, pk)).offset(page_offset).limit(limit).all()
        raise GenericError("Query compilation failed") from exc
    except Exception as exc:
        raise GenericError("Query execution failed") from exc


def paginate(object_query: Any, SAFRSObject: Any=None) -> Any:
    """
    this is where the query is executed, hence it's the bottleneck of the queries

    http://jsonapi.org/format/#fetching-pagination

    A server MAY choose to limit the number of resources returned
    in a response to a subset (“page”) of the whole set available.
    A server MAY provide links to traverse a paginated data set (“pagination links”).
    Pagination links MUST appear in the links object that corresponds
    to a collection. To paginate the primary data, supply pagination links
    in the top-level links object. To paginate an included collection
    returned in a compound document, supply pagination links in the
    corresponding links object.

    The following keys MUST be used for pagination links:

    first: the first page of data
    last: the last page of data
    prev: the previous page of data
    next: the next page of data

    We use page[offset] and page[limit], where
    offset is the number of records to offset by prior to returning resources

    :param object_query: SQLAalchemy query object
    :param SAFRSObject: optional
    :return: links, instances, count
    """

    page_offset, limit = _pagination_args()
    count = _pagination_count(object_query, SAFRSObject)
    ctx = maybe_jsonapi_context()
    if SAFRSObject is None:
        base_url = ""
    elif ctx is not None:
        base_url = ctx.collection_path(SAFRSObject)
    else:
        base_url = SAFRSObject._s_url
    links = _pagination_links(page_offset, limit, count, base_url)
    instances = _paginate_instances(object_query, page_offset, limit, SAFRSObject)
    return links, instances, count


def jsonapi_format_response(data: Any=None, meta: Any=None, links: Any=None, errors: Any=None, count: Any=None, include: Any=None) -> Any:
    """
    Create a response dict according to the json:api schema spec
    :param data : the objects that will be serialized
    :return: jsonapi formatted dictionary
    """
    prepare_relationship_batches(data)
    ctx = maybe_jsonapi_context()
    if ctx is not None:
        limit = int(ctx.get_page_limit())
    else:
        limit = get_request_param("page_limit", get_config("MAX_PAGE_LIMIT"))
        try:
            limit = int(limit)
        except ValueError:
            raise ValidationError("page[limit] error")
    if meta is None:
        meta = {}

    meta["limit"] = limit
    meta["count"] = meta["total"] = count

    jsonapi = dict(version="1.0")
    result = dict(data=data)

    if errors:
        result["errors"] = errors
    if meta:
        result["meta"] = meta
    if jsonapi:
        result["jsonapi"] = jsonapi
    if links:
        result["links"] = links

    result["included"] = safrs.base.Included

    return result
