from grocery_orders_api.repository.ProductRepository import ProductRepository
from grocery_orders_api.models.products import Product
from grocery_orders_api.schemas.products import ProductCreate
from grocery_orders_api.errors.errors import ProductDuplicateInsertException
class ProductService:
    def __init__(self):
        self.product_repository = ProductRepository()

    def create_product(self, product: ProductCreate) -> Product:
        # check if the same product name exist in the db
        is_product_exist = self.product_repository.is_product_present(product.name)
        if is_product_exist:
            raise ProductDuplicateInsertException(product.name)
        return self.product_repository.create_product(product)

    def get_product(self,product_id: int)  -> Product:
        return self.product_repository.get_product(product_id)

    def update_product(self, product_id, product: ProductCreate) -> Product:
        return self.product_repository.update_product(product_id, product)

    def delete_product(self, product_id: int) -> None:
        self.product_repository.delete_product(product_id)

    
