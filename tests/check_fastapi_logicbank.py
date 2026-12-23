"""Optional isolated check. Run python -m pytest tests/check_fastapi_logicbank.py
in a separate process because LogicBank activation changes global rule state.
"""
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, sessionmaker

from safrs import SAFRSBase
from safrs.fastapi import SafrsFastAPI


Base = declarative_base()


class Budget(SAFRSBase, Base):
    __tablename__ = "Budget"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int]


def test_real_constraint(tmp_path):
    pytest.importorskip("logic_bank")
    from logic_bank.logic_bank import LogicBank, Rule
    from logic_bank.util import ConstraintException

    engine = create_engine(f"sqlite:///{tmp_path / 'budget.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)

    def rules():
        Rule.constraint(validate=Budget, as_condition=lambda row: row.amount >= 0, error_msg="Negative budget")

    def session_factory():
        session = factory()
        LogicBank.activate(session=session, activator=rules)
        return session

    app = FastAPI()
    api = SafrsFastAPI(app, prefix="/api", session_factory=session_factory,
                       exception_handlers={ConstraintException: lambda exc: HTTPException(422, "Invalid budget")})
    api.expose_object(Budget)
    try:
        with TestClient(app) as client:
            for amount, status in [(-1, 422), (42, 201)]:
                response = client.post("/api/Budget", headers={"Content-Type": "application/vnd.api+json"},
                                       json={"data": {"type": "Budget", "attributes": {"amount": amount}}})
                assert response.status_code == status, response.text
                if status == 422:
                    assert response.json()["errors"][0]["detail"] == "Invalid budget"
                with factory() as fresh:
                    assert fresh.scalars(select(Budget.amount)).all() == ([] if amount < 0 else [42])
    finally:
        engine.dispose()
