"""Wire-level checks shared by the resource and relationship adapters."""
import os
from typing import Any

from werkzeug.http import parse_list_header, parse_options_header

from .errors import ValidationError

MEDIA_TYPE = "application/vnd.api+json"
_QUERY_FAMILIES = {"include", "fields", "page", "filter", "sort"}


def resolve_jsonapi_mode(value: str | None = None) -> str:
    """Resolve once at API construction so routes and requests stay in sync."""
    mode = os.environ.get("SAFRS_JSONAPI_MODE", "legacy") if value is None else value
    if mode not in ("legacy", "strict"):
        raise ValueError("SAFRS_JSONAPI_MODE must be 'legacy' or 'strict'")
    return mode


def validate_request(headers: Any, query: Any) -> None:
    # No JSON:API extensions are installed. Unknown profiles are ignored.
    media, params = parse_options_header(headers.get("content-type", ""))
    if media.lower() == MEDIA_TYPE and params.keys() - {"profile"}:
        raise ValidationError("Unsupported JSON:API media type parameter", 415)

    found = False
    for value in parse_list_header(headers.get("accept", "")):
        media, params = parse_options_header(value)
        if media.lower() != MEDIA_TYPE:
            continue
        found = True
        if not params.keys() - {"profile", "q"} and params.get("q", "1") != "0":
            break
    else:
        if found:
            raise ValidationError("No acceptable JSON:API representation", 406)

    for name in query:
        family = name.partition("[")[0]
        if family in _QUERY_FAMILIES:
            continue
        # The specification reserves all-lowercase ASCII base names.
        if not family or (family.isascii() and family.isalpha() and family.islower()):
            raise ValidationError("Unknown JSON:API query parameter")


def linkage(data: Any) -> Any:
    """Only call after applying the same access checks as a related read."""
    if data is None:
        return None
    if isinstance(data, (tuple, list)):
        return [linkage(item) for item in data]
    return {"type": data._s_type, "id": str(data.jsonapi_id)}
