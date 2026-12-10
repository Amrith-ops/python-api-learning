from grocery_orders_api.models.products import Product
from grocery_orders_api.schemas.products import ProductCreate
from grocery_orders_api.errors.errors import ProductNotFoundError, CategoryNotFoundException

class ProductRepository:
    def __init__(self):
        self.products = {}
        self.categories = {}
        self.products_by_category = {}
        self.next_id = 1
    
    def create_product(self, product: ProductCreate) -> Product:
        product_created = Product(
            id=self.next_id,
            name=product.name,
            category=product.category,
            price_paise=product.price_paise
        )
        self.products[self.next_id] = product_created
        if product.category not in self.products_by_category:
            self.products_by_category[product.category] = []
        self.products_by_category[product.category].append(product_created)
        self.next_id += 1
        return product_created
    
    def get_product(self, product_id: int) -> Product:
        product = self.products.get(product_id)
        if not product:
            raise ProductNotFoundError()
        return product

    def update_product(self, product_id: int, product: ProductCreate) -> Product:
        if product_id not in self.products:
            raise ProductNotFoundError()
        product_updated = Product(
            id=product_id,
            name=product.name,
            category=product.category,
            price_paise=product.price_paise
        )
        self.products[product_id] = product_updated
        return product_updated

    def delete_product(self, product_id: int) -> None:
        if product_id not in self.products:
            raise ProductNotFoundError()
        product = self.products[product_id]
        del self.products[product_id]
        self.products_by_category[product.category].remove(product)
        if not self.products_by_category[product.category]:
            del self.products_by_category[product.category]

    def get_products_by_category(self, category: str) -> list[Product]:
        if category not in self.products_by_category:
            raise CategoryNotFoundException(category)
        return self.products_by_category[category]

    def list_all_products(self) -> list[Product]:
        return list(self.products.values())

    def list_all_categories(self) -> list[str]:
        return list(self.products_by_category.keys())

    def is_product_present(self,product_name: str):
        return any([product_name == product.name for product in self.products.values()])

    
    