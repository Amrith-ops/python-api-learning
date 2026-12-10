class ProductNotFoundError(Exception):
    """Exception raised when a product is not found in the repository."""
    def __init__(self, product_id: int):
        self.product_id = product_id
        self.message = f"Product with id {product_id} not found"
        super().__init__(self.message)

class OrderNotFoundException(Exception):
    def __init__(self,order_id:int):
        self.order_id = order_id
        self.message = f"Order with id {order_id} not found"
        super().__init__(self.message)

class CategoryNotFoundException(Exception):
    def __init__(self,category:str):
        self.category = category
        self.message = f"Category {category} not found"
        super().__init__(self.message)