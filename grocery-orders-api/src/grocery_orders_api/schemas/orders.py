from datetime import datetime

from pydantic import BaseModel, Field

from grocery_orders_api.models.orders import OrderStatus


class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer_id: int
    items_orders: list[OrderItem] = Field(min_length=1)


class OrderLineOut(BaseModel):
    product_id: int
    quantity: int
    unit_price_paise: int

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    customer_id: int
    lines: list[OrderLineOut]
    status: OrderStatus
    created_at: datetime
    total_paise: int

    model_config = {"from_attributes": True}
