from grocery_orders_api.errors.errors import ProductNotFound
from grocery_orders_api.models.products import Product


class ProductRepository:
    """Stores products. Only saves and fetches: no business rules here."""

    def __init__(self):
        self._products: dict[int, Product] = {}
        self._next_id = 1

    def add(self, name: str, category: str, price_paise: int,
            cost_price_paise: int, stock: int) -> Product:
        product = Product(
            id=self._next_id,
            name=name,
            category=category,
            price_paise=price_paise,
            cost_price_paise=cost_price_paise,
            stock=stock,
        )
        self._products[product.id] = product
        self._next_id += 1
        return product

    def get(self, product_id: int) -> Product:
        product = self._products.get(product_id)
        if product is None:
            raise ProductNotFound(product_id)
        return product

    def save(self, product: Product) -> Product:
        if product.id not in self._products:
            raise ProductNotFound(product.id)
        self._products[product.id] = product
        return product

    def delete(self, product_id: int) -> None:
        if product_id not in self._products:
            raise ProductNotFound(product_id)
        del self._products[product_id]

    def list_all(self) -> list[Product]:
        return list(self._products.values())

    def list_pages(self,cursor:int | None, limit = 2):
        index_sorted = sorted(self._products)
        if cursor is not None:
            index_sorted = [i for i in index_sorted if i > cursor]
        return [self._products[i] for i in index_sorted[: limit] ]


    def list_by_category(self, category: str) -> list[Product]:
        # Filtering on read means there's no second dict to keep in step
        # when a product changes category or is deleted.
        return [p for p in self._products.values() if p.category == category]

    def list_categories(self) -> list[str]:
        return sorted({p.category for p in self._products.values()})

    def name_exists(self, name: str) -> bool:
        return any(p.name == name for p in self._products.values())
