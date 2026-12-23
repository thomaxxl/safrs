from safrs import SAFRSBase, jsonapi_attr, jsonapi_rpc
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Customer(SAFRSBase, Base):
    __tablename__ = "Customer"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]
    orders: Mapped[list["Order"]] = relationship(back_populates="customer", passive_deletes="all")


class Product(SAFRSBase, Base):
    __tablename__ = "Product"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price_cents: Mapped[int]
    lines: Mapped[list["OrderLine"]] = relationship(back_populates="product", passive_deletes="all")


class Order(SAFRSBase, Base):
    __tablename__ = "Order"
    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str]
    customer_id: Mapped[int] = mapped_column(ForeignKey("Customer.id"))
    status: Mapped[str] = mapped_column(default="draft", info={"readonly": True})
    customer: Mapped[Customer] = relationship(back_populates="orders")
    lines: Mapped[list["OrderLine"]] = relationship(back_populates="order", passive_deletes="all")

    @jsonapi_attr
    def total_cents(self) -> int:
        return sum(line.quantity * line.product.price_cents for line in self.lines)

    @total_cents.expression
    def total_cents(cls):
        from sqlalchemy import func, select
        return (select(func.coalesce(func.sum(OrderLine.quantity * Product.price_cents), 0))
                .join(Product).where(OrderLine.order_id == cls.id).correlate(cls).scalar_subquery())

    @jsonapi_rpc(http_methods=["POST"])
    def submit(self):
        self.status = "submitted"
        return {"status": self.status}


class OrderLine(SAFRSBase, Base):
    __tablename__ = "OrderLine"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("Order.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("Product.id"))
    quantity: Mapped[int]
    order: Mapped[Order] = relationship(back_populates="lines")
    product: Mapped[Product] = relationship(back_populates="lines")


EXPOSED = {Customer: "name", Product: "name", Order: "description", OrderLine: "id"}
