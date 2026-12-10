from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


@dataclass
class OrderLine:
    product_id: int
    quantity: int
    unit_price_paise: int   # copied from the product when the order is placed


@dataclass
class Order:
    id: int
    customer_id: int
    lines: list[OrderLine]
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def total_paise(self) -> int:
        return sum(line.unit_price_paise * line.quantity for line in self.lines)
