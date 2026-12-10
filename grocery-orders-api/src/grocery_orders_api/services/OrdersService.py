from grocery_orders_api.repository.OrderRepository import OrderRepository
from grocery_orders_api.schemas.orders import OrderCreate
from grocery_orders_api.errors.errors import CancelShippedOrderException

class OrderService:
    def __init__(self):
        self.order_repository = OrderRepository()
    
    def create_order(self, order: OrderCreate) -> None:
        # order input have been validated by pydantic schema, we can do other business validations 
        # to order first customer info must be present in db, buf for now im skipping it
        # 
        return self.order_repository.create_order(order)

    def get_order(self, order_id: int) -> None:
        return self.order_repository.get_order(order_id)

    def get_customer_orders(self, customer_id: int) -> None:
        return self.order_repository.get_customer_orders(customer_id)

    def cancel_order(self, order_id: int) -> None:
        order = self.order_repository.get_order(order_id)
        if order.status == "shipped":
            raise CancelShippedOrderException(order_id)
        return self.order_repository.update_order_status(order_id, "cancelled")

    def update_order_status(self, order_id: int, status: str) -> None:
        return self.order_repository.update_order_status(order_id, status)

    def ship_order(self, order_id: int) -> None:
        if self.order_repository.get_order(order_id).status == "shipped":
            print(f"Order with id {order_id} is already shipped")
        return self.order_repository.update_order_status(order_id, "shipped")

    
    
    