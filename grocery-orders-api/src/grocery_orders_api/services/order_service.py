from dataclasses import replace

from grocery_orders_api.errors.errors import InvalidOrderStatus, OutOfStock
from grocery_orders_api.models.orders import Order, OrderLine, OrderStatus
# from grocery_orders_api.repository.order_repository import OrderRepository
from grocery_orders_api.repository.UnitOfWork import UnitOfWork
# from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.schemas.orders import OrderCreate


class OrderService:
    def __init__(self, unit_of_work: UnitOfWork):
        # Both repositories are passed in. The product repository must be the
        # same one ProductService uses, or orders can't see any products.
        # self.orders = orders
        # self.products = products
        self.unit_of_work = unit_of_work

    def place_order(self, data: OrderCreate) -> Order:
        # Pydantic already checked the shape (quantity > 0, at least 1 item).
        # Here we check the business rules: product exists, enough stock.
        # Checking customers comes with login in a later step.
        lines = []
        for item in data.items_orders:
            product = self.unit_of_work.products.get(item.product_id)   # raises ProductNotFound
            if product.stock < item.quantity:
                raise OutOfStock(product.id, product.stock, item.quantity)
            # The price comes from our data, never from the client.
            lines.append(OrderLine(product.id, item.quantity, product.price_paise))

        # Only take stock once every line has passed, so a failed order
        # never leaves stock half-reduced.
        for line in lines:
            self._change_stock(line.product_id, -line.quantity)

        return self.unit_of_work.orders.add(data.customer_id, lines)

    def get_order(self, order_id: int) -> Order:
        return self.unit_of_work.orders.get(order_id)

    def list_orders(self, customer_id: int) -> list[Order]:
        return self.unit_of_work.orders.list_for_customer(customer_id)

    def cancel(self, order_id: int) -> Order:
        order = self.unit_of_work.orders.get(order_id)
        if order.status in (OrderStatus.SHIPPED, OrderStatus.CANCELLED):
            raise InvalidOrderStatus(order_id, order.status.value, "cancel")
        for line in order.lines:
            self._change_stock(line.product_id, line.quantity)
        return self.unit_of_work.orders.update_status(order_id, OrderStatus.CANCELLED)

    def ship(self, order_id: int) -> Order:
        order = self.unit_of_work.orders.get(order_id)
        if order.status not in (OrderStatus.PENDING, OrderStatus.PAID):
            raise InvalidOrderStatus(order_id, order.status.value, "ship")
        return self.unit_of_work.orders.update_status(order_id, OrderStatus.SHIPPED)

    def _change_stock(self, product_id: int, delta: int) -> None:
        # Save through the repository instead of editing the object in place,
        # so this keeps working when the dict becomes a database.
        product = self.unit_of_work.products.get(product_id)
        self.unit_of_work.products.save(replace(product, stock=product.stock + delta))
