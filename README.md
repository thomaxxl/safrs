[![Latest Version](https://img.shields.io/pypi/v/safrs.svg)](https://pypi.org/project/safrs/)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/safrs.svg)](https://pypi.org/project/safrs/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
![Python application](https://github.com/thomaxxl/safrs/workflows/Python%20application/badge.svg)
[![Codacy Badge](https://app.codacy.com/project/badge/Grade/de12c50717e8487db5dcc31907e627f7)](https://www.codacy.com/gh/thomaxxl/safrs/dashboard?utm_source=github.com&amp;utm_medium=referral&amp;utm_content=thomaxxl/safrs)
[![Downloads](https://pepy.tech/badge/safrs)](https://pepy.tech/project/safrs)

# SAFRS

Expose SQLAlchemy models as JSON:API resources and generate API documentation with minimal boilerplate.

[SAFRS 3.3.0 is available on PyPI](https://pypi.org/project/safrs/3.3.0/). The default install includes Flask. Install `safrs[fastapi]` to use FastAPI or both adapters.

[Try the live demo](https://safrs.pythonanywhere.com/docs) or read the [3.3.0 release notes](https://github.com/thomaxxl/safrs/releases/tag/3.3.0).

**Upgrading from 3.2?** Review the [upgrade guide](https://github.com/thomaxxl/safrs/wiki/Upgrading-to-3-3).
If you store values with SAFRS `JSONType`, upgrade all readers before allowing new writes.
SAFRS 3.2 cannot read the new UTF-8 JSON format.

![SAFRS demo](https://raw.githubusercontent.com/thomaxxl/safrs/master/docs/images/jsonapi.png)

## Start here

- [Wiki home](https://github.com/thomaxxl/safrs/wiki)
- [Quickstart (Flask)](https://github.com/thomaxxl/safrs/wiki/API-Creation)
- [Quickstart (FastAPI)](https://github.com/thomaxxl/safrs/wiki/Quickstart-FastAPI)
- [Examples](https://github.com/thomaxxl/safrs/wiki/Examples)
- [SAFRS playbook](https://github.com/thomaxxl/safrs/blob/master/safrs_playbook/README.md) with a runnable FastAPI and React-admin order app
- [SAFRS API design skill](https://github.com/thomaxxl/safrs/blob/master/skills/safrs-api-design/SKILL.md) for agents designing or reviewing Flask and FastAPI backends

To use the skill in another Codex project, copy the [`safrs-api-design` folder](https://github.com/thomaxxl/safrs/tree/master/skills/safrs-api-design/) into that project's `.agents/skills/` directory.
Try `$safrs-api-design Review how my app updates project members without losing members on other pages.`

## Functionality

- JSON:API collection and instance endpoints for SQLAlchemy models
- relationship endpoints and `include` support
- filtering, sorting, pagination, sparse fieldsets, and bulk request support
- custom RPC methods with `@jsonapi_rpc`
- generated Swagger / OpenAPI documentation
- serialization hooks, computed attributes, and model-level customization
- stateless service-style endpoints through `JABase`

## Install

Use Python 3.10 or later. Install from PyPI in your application's virtual environment.
For an editable install, run the checkout command from the repository root.

| Application | Install from PyPI | Editable install from a checkout |
| --- | --- | --- |
| Flask | `python -m pip install safrs` | `python -m pip install -e .` |
| FastAPI or both adapters | `python -m pip install "safrs[fastapi]"` | `python -m pip install -e ".[fastapi]"` |

The extra adds `fastapi[standard]` to the Flask installation. Use `safrs[fastapi]` in your requirements or lockfile inputs if your application imports `safrs.fastapi`. The quotes protect brackets in shells such as zsh. Existing `safrs[flask]` installs still work. The `all` extra includes both adapters. For development, see [testing and building SAFRS](https://github.com/thomaxxl/safrs/blob/master/tests/Readme.md).

To run Flask examples from this checkout, create a virtual environment in the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

For the broader example set, including auth and admin examples:

```bash
python -m pip install -r examples/requirements.txt
```

More setup details: [Installation wiki page](https://github.com/thomaxxl/safrs/wiki/Installation)

## Quick start from this repository

SAFRS models inherit both `SAFRSBase` and the SQLAlchemy model base. You then expose them with:

- `SafrsApi(...).expose_object(Model)` for Flask
- `SafrsFastAPI(...).expose_object(Model)` for the FastAPI adapter

### JSON:API behavior in 3.3

Both adapters default to `legacy`. Use a relationship URL to change membership.
A resource PATCH with changed linkage returns 403 in this mode. Missing targets
return 404. Both failures also reject the attribute changes.

To opt in to selected JSON:API 1.2 draft behaviors, pass `jsonapi_mode="strict"`
when creating either adapter or set `SAFRS_JSONAPI_MODE=strict` before startup.
Strict mode can replace authorized relationships and attributes in a single
resource PATCH. **Omit relationships you want to keep.** A partial page of IDs
would replace the entire collection. Follow `links.related` for full records
and `links.self` for identifiers.

Review the [client compatibility guide](https://github.com/thomaxxl/safrs/wiki/Compatibility)
and [audited draft behaviors](https://github.com/thomaxxl/safrs/blob/master/tests/jsonapi/README.md) before enabling strict mode.

### Run locally

Run the smallest Flask example:

```bash
python examples/mini_app.py
```

To run the FastAPI example, add the extra in the same environment.

```bash
python -m pip install -e ".[fastapi]"
python examples/mini_fastapi_app.py
```

For a complete FastAPI example with React-admin, see the [Northwind Docker demo](https://github.com/thomaxxl/safrs/blob/master/examples/docker_fastapi_demo/README.md).

## Example files worth opening first

- [`examples/mini_app.py`](https://github.com/thomaxxl/safrs/blob/master/examples/mini_app.py) — smallest Flask example
- [`examples/demo_relationship.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_relationship.py) — relationships and includes
- [`examples/mini_fastapi_app.py`](https://github.com/thomaxxl/safrs/blob/master/examples/mini_fastapi_app.py) — smallest FastAPI example
- [`examples/demo_fastapi.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_fastapi.py) — fuller FastAPI demo
- [`examples/demo_pythonanywhere_com.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_pythonanywhere_com.py) — broader Flask showcase
- [`examples/demo_stateless.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_stateless.py) — stateless / non-SQLAlchemy-style resource example

The full examples index is in the wiki: [Examples](https://github.com/thomaxxl/safrs/wiki/Examples)

## Documentation map

Getting started:

- [Installation](https://github.com/thomaxxl/safrs/wiki/Installation)
- [Quickstart (Flask)](https://github.com/thomaxxl/safrs/wiki/API-Creation)
- [Quickstart (FastAPI)](https://github.com/thomaxxl/safrs/wiki/Quickstart-FastAPI)

Core JSON:API behavior:

- [JSON:API basics](https://github.com/thomaxxl/safrs/wiki/API-Functionality)
- [Relationships and includes](https://github.com/thomaxxl/safrs/wiki/Relationships-and-Includes)
- [Filtering](https://github.com/thomaxxl/safrs/wiki/JsonApi-filtering)
- [Sorting, pagination, and sparse fieldsets](https://github.com/thomaxxl/safrs/wiki/Sorting-Pagination-and-Sparse-Fieldsets)
- [Content types and errors](https://github.com/thomaxxl/safrs/wiki/Content-Types-and-Errors)
- [Bulk requests](https://github.com/thomaxxl/safrs/wiki/Bulk-Requests)

Customization and extension:

- [RPC / custom methods](https://github.com/thomaxxl/safrs/wiki/RPC)
- [HTTP methods and hooks](https://github.com/thomaxxl/safrs/wiki/HTTP-Methods)
- [Endpoint decorators](https://github.com/thomaxxl/safrs/wiki/HTTP-Method-Decorators)
- [FastAPI security dependencies](https://github.com/thomaxxl/safrs/blob/master/docs/fastapi-security.md)
- [Security hardening and request limits](https://github.com/thomaxxl/safrs/blob/master/docs/security-hardening.md)
- [Serialization and `jsonapi_attr`](https://github.com/thomaxxl/safrs/wiki/JSON-encoding-and-decoding)
- [Security and access control](https://github.com/thomaxxl/safrs/wiki/Access-Control)
- [Configuration reference](https://github.com/thomaxxl/safrs/wiki/Configuration-Reference)

Advanced topics:

- [Stateless endpoints / JABase](https://github.com/thomaxxl/safrs/wiki/Instances-without-a-SQLAlchemy-model)
- [Troubleshooting](https://github.com/thomaxxl/safrs/wiki/Troubleshooting)
- [Docker / deployment](https://github.com/thomaxxl/safrs/wiki/Docker)
- [Existing databases](https://github.com/thomaxxl/safrs/wiki/Exposing-Existing-Databases)

## Computed attributes with `jsonapi_attr`

Use `@jsonapi_attr` when you want a targeted computed field instead of a broad `to_dict` override.

- Getter-only `@jsonapi_attr` fields are serialized as read-only attributes. Request writes are rejected with a client validation error.
- Direct Python assignment to a getter-only or `read_only=True` computed attr raises `AttributeError`.
- Getter+setter `@jsonapi_attr` fields accept raw request values. Raise `ValueError` or `TypeError` in the setter to surface a client validation error.
- Optional `parser=` and `validator=` hooks can normalize or reject request values before the setter runs.
- `@jsonapi_attr` declared on mixins or base classes is inherited by SAFRS subclasses.
- Metadata from the decorator docstring YAML before `---` can drive docs generation: `description`, `default`, `swagger_type`, and `swagger_format`.
- The decorator also accepts metadata kwargs directly, for example `@jsonapi_attr(description="Count", swagger_type="integer")`.
- `write_only=True` keeps a computed attr in request schemas/examples while omitting it from serialized responses.
- FastAPI request schemas and examples include writable computed attrs but omit read-only ones; response schemas mark read-only attrs and omit write-only ones.
- [FastAPI attribute-parsing parity and known adapter drift](https://github.com/thomaxxl/safrs/blob/master/docs/fastapi-parity.md)

Examples:

- [`examples/mini_examples/ex03_jsonapi_attr.py`](https://github.com/thomaxxl/safrs/blob/master/examples/mini_examples/ex03_jsonapi_attr.py)
- [`examples/demo_fastapi.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_fastapi.py)
- [`examples/demo_pythonanywhere_com.py`](https://github.com/thomaxxl/safrs/blob/master/examples/demo_pythonanywhere_com.py)

See the detailed behavior contract in the wiki: [Serialization and `jsonapi_attr`](https://github.com/thomaxxl/safrs/wiki/JSON-encoding-and-decoding)
