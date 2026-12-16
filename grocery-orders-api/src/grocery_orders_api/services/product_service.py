from dataclasses import replace

from grocery_orders_api.errors.errors import CategoryNotFound, ProductAlreadyExists
from grocery_orders_api.models.products import Product
from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.repository.UnitOfWork import UnitOfWork
from grocery_orders_api.schemas.products import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, unit_of_work: UnitOfWork):
        # The repository is passed in, not created here, so every service
        # shares the same store. Depends will do this hand-over later.
        self.unit_of_work = unit_of_work

    def create_product(self, data: ProductCreate) -> Product:
        if self.unit_of_work.products.name_exists(data.name):
            raise ProductAlreadyExists(data.name)
        return self.unit_of_work.products.add(**data.model_dump())

    def get_product(self, product_id: int) -> Product:
        return self.unit_of_work.products.get(product_id)

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        current = self.unit_of_work.products.get(product_id)
        changes = data.model_dump(exclude_unset=True)
        new_name = changes.get("name")
        if new_name and new_name != current.name and self.unit_of_work.products.name_exists(new_name):
            raise ProductAlreadyExists(new_name)
        return self.unit_of_work.products.save(replace(current, **changes))

    def delete_product(self, product_id: int) -> None:
        self.unit_of_work.products.delete(product_id)

    def list_products(self, category: str | None = None) -> list[Product]:
        if category is None:
            return self.unit_of_work.products.list_all()
        found = self.unit_of_work.products.list_by_category(category)
        if not found:
            raise CategoryNotFound(category)
        return found

    def list_categories(self) -> list[str]:
        return self.unit_of_work.products.list_categories()

    def list_page(self, cursor: int | None, limit: int = 2):
        return self.unit_of_work.products.list_pages(cursor, limit)

