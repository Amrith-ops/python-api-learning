from dataclasses import replace

from grocery_orders_api.errors.errors import CategoryNotFound, ProductAlreadyExists
from grocery_orders_api.models.products import Product
from grocery_orders_api.repository.UnitOfWork import UnitOfWork
from grocery_orders_api.schemas.products import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, unit_of_work: UnitOfWork):
        # Only the unit of work recipe is kept; each method opens its own
        # session with `with`.
        self.unit_of_work = unit_of_work

    def create_product(self, data: ProductCreate) -> Product:
        with self.unit_of_work as uow:
            if uow.products.name_exists(data.name):
                raise ProductAlreadyExists(data.name)
            return uow.products.add(**data.model_dump())

    def get_product(self, product_id: int) -> Product:
        with self.unit_of_work as uow:
            return uow.products.get(product_id)

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        with self.unit_of_work as uow:
            current = uow.products.get(product_id)
            changes = data.model_dump(exclude_unset=True)
            new_name = changes.get("name")
            if new_name and new_name != current.name and uow.products.name_exists(new_name):
                raise ProductAlreadyExists(new_name)
            return uow.products.save(replace(current, **changes))

    def delete_product(self, product_id: int) -> None:
        with self.unit_of_work as uow:
            uow.products.delete(product_id)

    def list_products(self, category: str | None = None) -> list[Product]:
        with self.unit_of_work as uow:
            if category is None:
                return uow.products.list_all()
            found = uow.products.list_by_category(category)
            if not found:
                raise CategoryNotFound(category)
            return found

    def list_categories(self) -> list[str]:
        with self.unit_of_work as uow:
            return uow.products.list_categories()

    def list_page(self, cursor: int | None, limit: int = 2):
        with self.unit_of_work as uow:
            return uow.products.list_pages(cursor, limit)
