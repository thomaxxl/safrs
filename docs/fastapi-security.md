# FastAPI security dependencies

The FastAPI adapter uses FastAPI's native dependency injection for
authentication and authorization. Pass `Depends(...)` or `Security(...)` to
`SafrsFastAPI` to protect every exposed model:

```python
from fastapi import Depends, FastAPI, HTTPException, Request

from safrs.fastapi import SafrsFastAPI


def require_user(request: Request) -> None:
    if request.headers.get("authorization") != "Bearer example-token":
        raise HTTPException(status_code=401, detail="Unauthorized")


app = FastAPI()
api = SafrsFastAPI(
    app,
    prefix="/api",
    dependencies=[Depends(require_user)],
)
api.expose_object(User)
api.expose_object(Book)
```

Constructor dependencies run for every generated collection, instance,
relationship, and RPC route. To protect one model instead, pass dependencies
when exposing it:

```python
api = SafrsFastAPI(app, prefix="/api")
api.expose_object(
    User,
    dependencies=[Depends(require_user)],
)
```

Use `Security(...)` in the same positions when the dependency needs OAuth2
scopes or another FastAPI security scheme:

```python
from fastapi import Security

api.expose_object(
    User,
    dependencies=[Security(require_user, scopes=["users:read"])],
)
```

`Model.decorators` and Flask `method_decorators` are not supported by the
FastAPI adapter. A model with a non-empty `decorators` list is rejected during
route registration. Move that authorization logic into a FastAPI dependency.
The Flask adapter continues to support model decorators.

## Request sessions and transaction ownership

For independent FastAPI applications in one process, pass each adapter a
synchronous SQLAlchemy session factory. The factory must return a fresh session
per request. Use a driver that supports sequential use across worker threads.

```python
from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import sessionmaker

from safrs import current_session
from safrs.fastapi import SafrsFastAPI


def make_api(engine, verify_user, rule_error):
    def identify():
        current_session().info["principal"] = verify_user()

    return SafrsFastAPI(
        FastAPI(),
        prefix="/api",
        session_factory=sessionmaker(bind=engine),
        dependencies=[identify],
        exception_handlers={rule_error: lambda exc: HTTPException(422, "Rule rejected")},
    )
```

Expose models on the returned adapter as usual. The binding covers SAFRS
routes and routes using `api.default_dependencies`. Use `current_session()`
in custom model methods, dependencies and RPC code. Direct references to
`safrs.DB.session` still use the legacy global. Outside a binding, including
ordinary Flask usage, `current_session()` also uses that global. An expired
copied context raises an error. Create separate sessions for background work.
The factory does not enforce tenant or row policies.

SAFRS commits tracked writes before sending HTTP success. A write to a
concrete model with `db_commit = False` disables automatic commit for the
whole request. As before, manually managed writes must be committed by their
owner before returning or the remaining transaction rolls back. Setting
`cleanup_session=False` transfers close/remove responsibility to the host.
Read streams retain their session through response delivery. A write stream
must finish its database work before returning the response.

The optional `exception_handlers` mapping uses the closest matching exception
class. A synchronous callback returns a FastAPI `HTTPException` with a safe
error detail. Mapping applies to errors reaching the adapter's operation or
commit handler. Existing validation and JSON:API errors retain their standard
handling when no override applies. Exceptions already converted by the model
layer reach the adapter in their converted form.

Related collection links preserve the parent path and query options. Following
a link uses offset/limit, even if the request used number/size. Both
`meta.count` and `meta.total` describe the filtered collection. Use the
length of `data` for the number of records on this page.
