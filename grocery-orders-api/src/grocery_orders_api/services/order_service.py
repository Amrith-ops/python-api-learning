from dataclasses import replace

from grocery_orders_api.errors.errors import InvalidOrderStatus, OutOfStock
from grocery_orders_api.models.orders import Order, OrderLine, OrderStatus
from grocery_orders_api.repository.UnitOfWork import UnitOfWork
from grocery_orders_api.schemas.orders import OrderCreate


class OrderService:
    def __init__(self, unit_of_work: UnitOfWork):
        # Only the unit of work recipe is kept. Each method opens a fresh
        # bill (session) with `with`, and request data stays in local variables.
        self.unit_of_work = unit_of_work

    def place_order(self, data: OrderCreate) -> Order:
        # Pydantic already checked the shape (quantity > 0, at least 1 item).
        # Here we check the business rules: product exists, enough stock.
        # Everything inside `with` is one transaction: all saved, or none.
        with self.unit_of_work as uow:
            lines = []
            for item in data.items_orders:
                product = uow.products.get(item.product_id)   # raises ProductNotFound
                if product.stock < item.quantity:
                    raise OutOfStock(product.id, product.stock, item.quantity)
                # The price comes from our data, never from the client.
                lines.append(OrderLine(product.id, item.quantity, product.price_paise))

            for line in lines:
                self._change_stock(uow, line.product_id, -line.quantity)

            return uow.orders.add(data.customer_id, lines)

    def get_order(self, order_id: int) -> Order:
        with self.unit_of_work as uow:
            return uow.orders.get(order_id)

    def list_orders(self, customer_id: int) -> list[Order]:
        with self.unit_of_work as uow:
            return uow.orders.list_for_customer(customer_id)

    def cancel(self, order_id: int) -> Order:
        with self.unit_of_work as uow:
            order = uow.orders.get(order_id)
            if order.status in (OrderStatus.SHIPPED, OrderStatus.CANCELLED):
                raise InvalidOrderStatus(order_id, order.status.value, "cancel")
            for line in order.lines:
                self._change_stock(uow, line.product_id, line.quantity)
            return uow.orders.update_status(order_id, OrderStatus.CANCELLED)

    def ship(self, order_id: int) -> Order:
        with self.unit_of_work as uow:
            order = uow.orders.get(order_id)
            if order.status not in (OrderStatus.PENDING, OrderStatus.PAID):
                raise InvalidOrderStatus(order_id, order.status.value, "ship")
            return uow.orders.update_status(order_id, OrderStatus.SHIPPED)

    def _change_stock(self, uow: UnitOfWork, product_id: int, delta: int) -> None:
        # Takes the open uow, so the stock change lands on the same bill
        # as the order and is committed or rolled back with it.
        product = uow.products.get(product_id)
        uow.products.save(replace(product, stock=product.stock + delta))
