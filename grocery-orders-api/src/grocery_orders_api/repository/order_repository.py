from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from grocery_orders_api.errors.errors import OrderNotFound
from grocery_orders_api.models.orders import Order, OrderLine, OrderStatus
from grocery_orders_api.orm.order_record import OrderLineRecord, OrderRecord


engine = create_engine(
    "postgresql+psycopg://grocery:grocery@localhost:5432/grocery",
    echo=True,
)


class OrderRepository:
    """Stores orders. Only saves and fetches: no business rules here."""

    def __init__(self,session: Session):
        self.session = session

    def to_orderrow(self, order: Order) -> OrderRecord:
        return OrderRecord(
            customer_id=order.customer_id,
            status=order.status.value,
            created_at=order.created_at,
            lines=[
                OrderLineRecord(
                    product_id=line.product_id,
                    quantity=line.quantity,
                    unit_price_paise=line.unit_price_paise,
                )
                for line in order.lines
            ],
        )

    def from_orderrow(self, order_row: OrderRecord) -> Order:
        return Order(
            id=order_row.id,
            customer_id=order_row.customer_id,
            lines=[
                OrderLine(
                    product_id=line.product_id,
                    quantity=line.quantity,
                    unit_price_paise=line.unit_price_paise,
                )
                for line in order_row.lines
            ],
            status=OrderStatus(order_row.status),
            created_at=order_row.created_at,
        )

    def add(self, customer_id: int, lines: list[OrderLine]) -> Order:
        raise RuntimeError("crash before saving order")
        order = Order(id=0, customer_id=customer_id, lines=lines)
        order_row = self.to_orderrow(order)
        with Session(engine) as session:
            session.add(order_row)
            session.commit()
            session.refresh(order_row)
            session.refresh(order_row, attribute_names=["lines"])
            return self.from_orderrow(order_row)

    def get(self, order_id: int) -> Order:
        with Session(engine) as session:
            order_row = session.get(OrderRecord, order_id)
            if order_row is None:
                raise OrderNotFound(order_id)
            session.refresh(order_row, attribute_names=["lines"])
            return self.from_orderrow(order_row)

    def list_for_customer(self, customer_id: int) -> list[Order]:
        statement = (
            select(OrderRecord)
            .where(OrderRecord.customer_id == customer_id)
            .order_by(OrderRecord.id)
        )
        with Session(engine) as session:
            order_rows = session.scalars(statement).all()
            return [self.from_orderrow(order_row) for order_row in order_rows]

    def update_status(self, order_id: int, status: OrderStatus) -> Order:
        with Session(engine) as session:
            order_row = session.get(OrderRecord, order_id)
            if order_row is None:
                raise OrderNotFound(order_id)
            order_row.status = status.value
            session.commit()
            session.refresh(order_row)
            session.refresh(order_row, attribute_names=["lines"])
            return self.from_orderrow(order_row)
