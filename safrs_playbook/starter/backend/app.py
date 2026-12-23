from fastapi import FastAPI, Response
from safrs.fastapi.api import SafrsFastAPI

from db import Session, scope as request_scope
from models import EXPOSED
from seed import initialize

initialize()
app = FastAPI(title="Order API", openapi_url="/jsonapi.json")


class SessionScope:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        token = request_scope.set(object())
        try:
            await self.app(scope, receive, send)
        finally:
            Session.remove()
            request_scope.reset(token)


app.add_middleware(SessionScope)
api = SafrsFastAPI(app, prefix="/api")
for model in EXPOSED:
    api.expose_object(model)


@app.get("/healthz", include_in_schema=False)
def health():
    return {"ok": True}


@app.get("/ui/admin/admin.yaml", include_in_schema=False)
def metadata():
    from metadata import admin_yaml
    return Response(admin_yaml(app.openapi()["paths"]), media_type="application/yaml")
