
from grocery_orders_api.services.order_service import OrderService
from grocery_orders_api.services.product_service import ProductService
from grocery_orders_api.container.container import Container

"""
The container builds repositories and services recursively. One Container
instance is used so repositories are cached and shared across services.
"""

container = Container()
product_service = container.get_object(ProductService)
order_service = container.get_object(OrderService)

print(f"product service created in dependency container: {product_service}")