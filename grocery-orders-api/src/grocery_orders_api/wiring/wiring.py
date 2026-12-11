from grocery_orders_api.repository.order_repository import OrderRepository
from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.services.order_service import OrderService
from grocery_orders_api.services.product_service import ProductService

product_repo = ProductRepository()
order_repo = OrderRepository()

product_service = ProductService(product_repo)
order_service = OrderService(order_repo, product_repo)   # same product_repo