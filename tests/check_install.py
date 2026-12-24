"""Smoke-test an installed SAFRS wheel in a fresh venv with python -I."""

import argparse
from importlib.metadata import metadata, version
from importlib.util import find_spec

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from safrs import SAFRSBase, SafrsApi, __version__


def check_flask() -> None:
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    db = SQLAlchemy(app)

    class User(SAFRSBase, db.Model):
        __tablename__ = "Users"
        id = db.Column(db.Integer, primary_key=True)

    with app.app_context():
        db.create_all()
        SafrsApi(app, app_db=db, prefix="/api").expose_object(User)

    client = app.test_client()
    assert client.get("/api/swagger.json").status_code == 200
    response = client.get("/api/Users/")
    assert response.status_code == 200 and response.get_json()["data"] == []


def check_missing_fastapi() -> None:
    assert find_spec("fastapi") is None
    try:
        import safrs.fastapi
    except ModuleNotFoundError as exc:
        assert exc.name == "fastapi" and "safrs[fastapi]" in str(exc), exc
    else:
        raise AssertionError("Expected the optional FastAPI import to fail")


def check_fastapi() -> None:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sqlalchemy import Column, Integer, create_engine
    from sqlalchemy.orm import declarative_base, sessionmaker
    from sqlalchemy.pool import StaticPool

    from safrs.fastapi import SafrsFastAPI

    Base = declarative_base()

    class Item(SAFRSBase, Base):
        __tablename__ = "Items"
        id = Column(Integer, primary_key=True)

    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    app = FastAPI()
    SafrsFastAPI(app, prefix="/api", session_factory=sessionmaker(bind=engine)).expose_object(Item)
    with TestClient(app) as client:
        assert client.get("/openapi.json").status_code == 200
        response = client.get("/api/Items/")
        assert response.status_code == 200 and response.json()["data"] == []
    engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("flask", "fastapi"))
    mode = parser.parse_args().mode
    assert version("safrs") == __version__
    assert metadata("safrs")["License-Expression"] == "GPL-3.0-only"
    check_flask()
    if mode == "flask":
        check_missing_fastapi()
    else:
        check_fastapi()
    print(f"SAFRS installed-wheel checks passed ({mode})")
