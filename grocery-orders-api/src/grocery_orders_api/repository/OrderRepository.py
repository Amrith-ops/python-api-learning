from grocery_orders_api.models.orders import Order
from grocery_orders_api.schemas.orders import OrderCreate
from grocery_orders_api.repository.ProductRepository import ProductRepository
from grocery_orders_api.errors.errors import ProductNotFoundError, OrderNotFoundException

class OrderRepository:
    def __init__(self):
        self.orders = {}
        self.customer_orders = {}
        self.product_repository = ProductRepository()
        self.next_order_id = 1
    
    def create_order(self, order: OrderCreate) -> Order:
        # order create input line item doesn't have price, we need to fetch the price from product repository
        items_with_price = []
        for item in order.items_orders:
            product = self.product_repository.get_product(item.product_id)
            if not product:
                raise ProductNotFoundError(item.product_id)
            items_with_price.append({**item.dict(), "price_paise": product.price_paise})
        order_created = Order(
            id=self.next_order_id,
            customer_id=order.customer_id,
            items_orders=items_with_price,
            status="pending"
        )
        self.orders[self.next_order_id] = order_created
        self.customer_orders[order.customer_id] = order_created
        self.next_order_id += 1
        return self.orders[self.next_order_id - 1]

    def get_order(self, order_id: int) -> Order:
        if order_id not in self.orders:
            raise OrderNotFoundException(order_id)
        return self.orders[order_id]

    def get_customer_orders(self, customer_id: int) -> list[Order]:
        if customer_id not in self.customer_orders:
            return []
        return [self.customer_orders[customer_id]]
    def update_order_status(self, order_id: int, status: str) -> Order:
        if order_id not in self.orders:
            raise OrderNotFoundException(order_id)
        order = self.orders[order_id]
        order.status = status
        return order