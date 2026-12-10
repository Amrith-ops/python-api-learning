from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

@dataclass
class OrderLine:
    product_id: int
    quantity: int
    price: float

class OrderStatus(str,Enum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"
    
@dataclass
class Order:
    id: int
    customer_id: int
    lines: list[OrderLine]
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def sum_price(self) -> float:
        return sum(line.price * line.quantity for line in self.lines)