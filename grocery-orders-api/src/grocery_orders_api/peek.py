from typing import get_type_hints
from grocery_orders_api.services.order_service import OrderService

print(get_type_hints(OrderService.__init__))