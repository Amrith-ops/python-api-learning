from datetime import datetime
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from grocery_orders_api.orm.product_record import Base



class OrderLineRecord(Base):
    __tablename__="order_lines"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id : Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[int]
    unit_price_paise: Mapped[int]

class OrderRecord(Base):
    __tablename__= "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id : Mapped[int]
    lines: Mapped[list["OrderLineRecord"]] = relationship()
    status: Mapped[str]
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True))