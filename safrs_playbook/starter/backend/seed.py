from sqlalchemy import inspect
from db import Session, engine
from models import Base, Customer, Order, OrderLine, Product


def initialize():
    fresh = not inspect(engine).has_table(Customer.__tablename__)
    Base.metadata.create_all(engine)
    if not fresh:
        return
    try:
        with Session.begin():
            customer = Customer(name="Ada Reed", email="ada@example.org")
            pen = Product(name="Pen", price_cents=250)
            book = Product(name="Notebook", price_cents=600)
            order = Order(description="Office supplies", customer=customer)
            Session.add_all([OrderLine(order=order, product=pen, quantity=2),
                             OrderLine(order=order, product=book, quantity=1)])
    finally:
        Session.remove()
