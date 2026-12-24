from typing import Any
import datetime
import sqlalchemy
from .util import column_python_type
from .errors import ValidationError


def _parse_datetime_value(attr_val: Any) -> datetime.datetime:
    date_str = str(attr_val)
    if "." in date_str:
        return datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S.%f")
    return datetime.datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")


def _parse_time_value(attr_val: Any) -> datetime.time:
    date_str = str(attr_val)
    if "." in date_str:
        return datetime.datetime.strptime(str(attr_val), "%H:%M:%S.%f").time()
    return datetime.datetime.strptime(str(attr_val), "%H:%M:%S").time()


def _parse_bool_value(attr_val: str) -> bool:
    lowered = attr_val.lower()
    if lowered in {"1", "true", "yes", "on"}:
        return True
    if lowered in {"0", "false", "no", "off"}:
        return False
    raise ValueError("invalid boolean")


def _parse_temporal_attr(column: Any, attr_val: Any) -> tuple[bool, Any]:
    if column.type.python_type == datetime.datetime:
        try:
            return True, _parse_datetime_value(attr_val)
        except (NotImplementedError, TypeError, ValueError) as exc:
            raise ValidationError("Invalid datetime value") from exc
    if column.type.python_type == datetime.date:
        try:
            return True, datetime.datetime.strptime(str(attr_val), "%Y-%m-%d")
        except (NotImplementedError, TypeError, ValueError) as exc:
            raise ValidationError("Invalid date value") from exc
    if column.type.python_type == datetime.time:
        try:
            return True, _parse_time_value(attr_val)
        except (NotImplementedError, TypeError, ValueError) as exc:
            raise ValidationError("Invalid time value") from exc
    return False, attr_val


def parse_attr(column: Any, attr_val: Any) -> Any:
    """
    Parse the supplied `attr_val` so it can be saved in the SQLAlchemy `column`

    :param attr: SQLAlchemy column
    :param attr_val: jsonapi attribute value
    :return: processed value
    """
    if attr_val is None and column.default:
        attr_val = column.default.arg
        return attr_val

    if attr_val is None:
        return attr_val

    if getattr(column, "python_type", None):
        # It's possible for a column to specify a custom python_type to use for deserialization
        try:
            attr_val = column.python_type(attr_val)
        except (TypeError, ValueError, OverflowError) as exc:
            column_name = getattr(column, "name", getattr(column, "key", "<unknown>"))
            raise ValidationError(f'Invalid value for attribute "{column_name}"') from exc

    python_type = column_python_type(column)
    if python_type is None:
        return attr_val

    # skip type coercion on JSON columns, since they could be anything
    if type(column.type) is sqlalchemy.sql.sqltypes.JSON:
        return attr_val

    parsed, parsed_value = _parse_temporal_attr(column, attr_val)
    if parsed:
        return parsed_value
    try:
        if python_type is bool and isinstance(attr_val, str):
            return _parse_bool_value(attr_val)
        attr_val = python_type(attr_val)
    except (TypeError, ValueError, OverflowError) as exc:
        column_name = getattr(column, "name", getattr(column, "key", "<unknown>"))
        raise ValidationError(f'Invalid value for attribute "{column_name}"') from exc

    return attr_val
