from fastapi import APIRouter, Response
from grocery_orders_api.schemas.orders import OrderCreate, OrderOut
from grocery_orders_api.wiring.wiring import order_service

order_router = APIRouter(prefix="/orders", tags=["orders"])

@order_router.post(path="", status_code=201, response_model=OrderOut)
def create_order(order_create: OrderCreate, response: Response):
    order = order_service.place_order(order_create)
    response.headers["Location"] = f"/orders/{order.id}"
    return order

@order_router.get(path="", response_model=list[OrderOut])
def list_orders(customer_id: int):
    return order_service.list_orders(customer_id)

@order_router.get(path="/{order_id}", response_model=OrderOut)
def get_order(order_id: int):
    return order_service.get_order(order_id)

@order_router.post(path="/{order_id}/ship", response_model=OrderOut)
def ship_order(order_id: int):
    return order_service.ship(order_id)

@order_router.post(path="/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int):
    return order_service.cancel(order_id)
