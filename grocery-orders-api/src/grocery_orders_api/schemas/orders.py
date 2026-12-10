from pydantic import BaseModel, Field

class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    customer_id: int
    items_orders: list[OrderItem] = Field(min_items=1)

class OrderOut(BaseModel):
    id: int
    customer_id: int
    items_orders: list[OrderItem]
    status: str
    created_at: str
    sum_price: float