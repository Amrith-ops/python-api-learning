from grocery_orders_api.errors.errors import OrderNotFound
from grocery_orders_api.models.orders import Order, OrderLine, OrderStatus


class OrderRepository:
    """Stores orders. Only saves and fetches: no business rules here."""

    def __init__(self):
        self._orders: dict[int, Order] = {}
        self._by_customer: dict[int, list[int]] = {}
        self._next_id = 1

    def add(self, customer_id: int, lines: list[OrderLine]) -> Order:
        order = Order(id=self._next_id, customer_id=customer_id, lines=lines)
        self._orders[order.id] = order
        self._by_customer.setdefault(customer_id, []).append(order.id)
        self._next_id += 1
        return order

    def get(self, order_id: int) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFound(order_id)
        return order

    def list_for_customer(self, customer_id: int) -> list[Order]:
        return [self._orders[i] for i in self._by_customer.get(customer_id, [])]

    def update_status(self, order_id: int, status: OrderStatus) -> Order:
        order = self.get(order_id)
        order.status = status
        return order
