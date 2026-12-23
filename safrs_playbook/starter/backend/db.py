import os
from contextvars import ContextVar
from pathlib import Path
from types import SimpleNamespace

import safrs
from sqlalchemy import create_engine, event
from sqlalchemy.orm import scoped_session, sessionmaker

from models import Base

path = Path(os.getenv("STARTER_DB", Path(__file__).with_name("demo.sqlite")))
engine = create_engine(f"sqlite:///{path.resolve()}")


@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, _):
    connection.execute("PRAGMA foreign_keys=ON")


# FastAPI can run successive dependencies on different worker threads.
scope = ContextVar("request_scope", default=None)
Session = scoped_session(sessionmaker(engine, expire_on_commit=False), scopefunc=scope.get)
safrs.DB = SimpleNamespace(session=Session, Model=Base)
