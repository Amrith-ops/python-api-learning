
from sqlalchemy.orm import sessionmaker
from grocery_orders_api.services.order_service import OrderService
from grocery_orders_api.services.product_service import ProductService
from grocery_orders_api.container.container import Container
from grocery_orders_api.repository.UnitOfWork import UnitOfWork
from grocery_orders_api.repository.product_repository import engine
from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.repository.order_repository import OrderRepository

"""
The container builds repositories and services recursively. One Container
instance is used so repositories are cached and shared across services.
"""

container = Container()
unit_of_work = UnitOfWork(
    sessionmaker(engine),
    product_repository= ProductRepository,
    order_repository=OrderRepository
)

container.register(UnitOfWork, unit_of_work)

product_service = container.get_object(ProductService)
order_service = container.get_object(OrderService)


print(f"product service created in dependency container: {product_service}")