class DomainError(Exception):
    """Base for all business-rule errors. Knows nothing about HTTP."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFound(DomainError):
    """Something the caller asked for doesn't exist. The API maps it to 404."""


class Conflict(DomainError):
    """The request breaks a business rule. The API maps it to 409."""


class ProductNotFound(NotFound):
    def __init__(self, product_id: int):
        self.product_id = product_id
        super().__init__(f"Product with id {product_id} not found")


class OrderNotFound(NotFound):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Order with id {order_id} not found")


class CategoryNotFound(NotFound):
    def __init__(self, category: str):
        self.category = category
        super().__init__(f"Category {category} not found")


class ProductAlreadyExists(Conflict):
    def __init__(self, product_name: str):
        self.product_name = product_name
        super().__init__(f"Product named {product_name} already exists")


class OutOfStock(Conflict):
    def __init__(self, product_id: int, available: int, requested: int):
        self.product_id = product_id
        super().__init__(
            f"Product {product_id} has {available} in stock, {requested} requested"
        )


class InvalidOrderStatus(Conflict):
    """Raised when an order can't move from its current status to the new one,
    for example cancelling a shipped order or shipping a cancelled one."""

    def __init__(self, order_id: int, current: str, action: str):
        self.order_id = order_id
        super().__init__(f"Cannot {action} order {order_id}: it is {current}")
