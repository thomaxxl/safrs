# -*- coding: utf-8 -*-

from importlib.util import find_spec

if find_spec("fastapi") is None:
    raise ModuleNotFoundError(
        'The SAFRS FastAPI adapter requires FastAPI. Install it with `python -m pip install "safrs[fastapi]"`.',
        name="fastapi",
    )

from .api import SafrsFastAPI
from .responses import JSONAPIResponse

__all__ = ("SafrsFastAPI", "JSONAPIResponse")
