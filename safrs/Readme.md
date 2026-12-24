# SAFRS package map

Start with the [quickstarts](https://github.com/thomaxxl/safrs/wiki) to build an application.
For the code behind a request, follow the adapter to the shared model and transaction code.

| Area | Entry points |
| --- | --- |
| Models and attributes | [SAFRSBase](base.py), [attribute parsing](attr_parse.py), [computed attributes](jsonapi_attr.py), [column types](safrs_types.py) |
| Flask | [Registration](safrs_api.py), [resources](jsonapi.py), [Swagger](swagger_doc.py) |
| FastAPI | [Registration and resources](fastapi/api.py), [relationships](fastapi/relationships.py), [schemas](fastapi/schemas/) |
| JSON:API | [Mode and request checks](jsonapi_protocol.py), [request context](jsonapi_context.py), [formatting](jsonapi_formatting.py) |
| Transactions | [Runtime bindings](runtime.py), [session and transaction handling](tx.py) |
| Access | [Authorization policies](authorization.py), [FastAPI dependencies](fastapi/authorization.py) |
| Query behavior | [Filtering](filtering.py), [relationship reads](relationship_read.py), [counts](query_count.py) |
| Methods | [RPC handling](rpc.py), [model helpers](api_methods.py) |

See the [test guide](../tests/Readme.md) for running adapter, compatibility and packaging checks.
