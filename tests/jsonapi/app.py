"""One adapter per process because SAFRS registration changes global state."""
import json
from types import SimpleNamespace

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

from safrs import SAFRSBase, SafrsApi

MEDIA = "application/vnd.api+json"
db = SQLAlchemy()


class Author(SAFRSBase, db.Model):
    __tablename__ = _s_collection_name = "authors"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80))
    books = db.relationship("Book", back_populates="author")


class Book(SAFRSBase, db.Model):
    __tablename__ = _s_collection_name = "books"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80))
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"))
    author = db.relationship(Author, back_populates="books")


def create_app(adapter, mode=None):
    options = {} if mode is None else {"jsonapi_mode": mode}
    if adapter == "flask":
        app = Flask(__name__)
        app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://")
        db.init_app(app)
        with app.app_context():
            engine = db.engine
            api = SafrsApi(app, app_db=db, swaggerui_blueprint=False, prefix="/api", **options)
            for model in (Author, Book):
                api.expose_object(model)
    else:
        from fastapi import FastAPI
        from safrs.fastapi.api import SafrsFastAPI

        app = FastAPI()
        engine = create_engine("sqlite://", poolclass=StaticPool,
                               connect_args={"check_same_thread": False})
        database = SimpleNamespace(Model=db.Model, session=scoped_session(sessionmaker(bind=engine)))
        api = SafrsFastAPI(app, prefix="/api", app_db=database, **options)
        for model in (Author, Book):
            api.expose_object(model)
    db.metadata.create_all(engine)
    reset(engine)
    return app, engine


def reset(engine):
    with engine.begin() as conn:
        conn.execute(Book.__table__.delete())
        conn.execute(Author.__table__.delete())
        conn.execute(Author.__table__.insert(), [{"id": 1, "name": "Ada"}, {"id": 2, "name": "Ben"}])
        conn.execute(Book.__table__.insert(), [
            {"id": 1, "title": "B", "author_id": 1},
            {"id": 2, "title": "A", "author_id": 1},
            {"id": 3, "title": "C", "author_id": None},
        ])


class Probe:
    def __init__(self, adapter, mode=None):
        app, self.engine = create_app(adapter, mode)
        self.flask = adapter == "flask"
        if self.flask:
            self.client = app.test_client()
        else:
            from fastapi.testclient import TestClient
            self.client = TestClient(app, raise_server_exceptions=False, follow_redirects=False)

    def request(self, path, method="GET", data=None, accept=MEDIA, content_type=MEDIA):
        headers = {"Accept": accept}
        body = None
        if data is not None:
            headers["Content-Type"] = content_type
            body = json.dumps({"data": data})
        if self.flask:
            response = self.client.open(path, method=method, headers=headers, data=body)
            raw = response.data
        else:
            response = self.client.request(method, path, headers=headers, content=body)
            raw = response.content
        try:
            doc = json.loads(raw)
        except ValueError:
            doc = raw.decode(errors="replace")[:200] if raw else None
        return response.status_code, response.headers, doc
