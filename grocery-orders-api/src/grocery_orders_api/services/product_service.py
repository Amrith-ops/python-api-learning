from dataclasses import replace

from grocery_orders_api.errors.errors import CategoryNotFound, ProductAlreadyExists
from grocery_orders_api.models.products import Product
from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.schemas.products import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, products: ProductRepository):
        # The repository is passed in, not created here, so every service
        # shares the same store. Depends will do this hand-over later.
        self.products = products
        self.next_cursor = 0

    def create_product(self, data: ProductCreate) -> Product:
        if self.products.name_exists(data.name):
            raise ProductAlreadyExists(data.name)
        return self.products.add(**data.model_dump())

    def get_product(self, product_id: int) -> Product:
        return self.products.get(product_id)

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        current = self.products.get(product_id)
        changes = data.model_dump(exclude_unset=True)
        new_name = changes.get("name")
        if new_name and new_name != current.name and self.products.name_exists(new_name):
            raise ProductAlreadyExists(new_name)
        return self.products.save(replace(current, **changes))

    def delete_product(self, product_id: int) -> None:
        self.products.delete(product_id)

    def list_products(self, category: str | None = None) -> list[Product]:
        if category is None:
            return self.products.list_all()
        found = self.products.list_by_category(category)
        if not found:
            raise CategoryNotFound(category)
        return found

    def list_categories(self) -> list[str]:
        return self.products.list_categories()

    def list_page(self,cursor:int |None, limit = 2) :
        product_list = self.products.list_pages(cursor,limit)
        """
        Limit is taken as comparison here, handles when the number of
        products are in odd number
        """
        if len(product_list) == limit:
            self.next_cursor = product_list[-1].id
        else:
            self.next_cursor = None
        return product_list, self.next_cursor

