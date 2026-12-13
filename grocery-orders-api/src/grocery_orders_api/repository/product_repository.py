from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from grocery_orders_api.errors.errors import ProductNotFound
from grocery_orders_api.models.products import Product
from grocery_orders_api.orm.product_record import ProductRecord

engine = create_engine(
    "postgresql+psycopg://grocery:grocery@localhost:5432/grocery",
        echo=True,
)

class ProductRepository:
    """Stores products. Only saves and fetches: no business rules here."""

    def __init__(self):
        self._products: dict[int, Product] = {}
        self._next_id = 1

    def to_productrow(product: Product):
        return ProductRecord(
            name = product.name,
            category = product.category,
            price_paise = product.price_paise,
            cost_price_paise = product.cost_price_paise,
            stock = product.stock
        )

    def from_productrow(product_row: ProductRecord) -> Product:
        return Product(
            id = product_row.id,
            name = product_row.name,
            price_paise=product_row.price_paise,
            cost_price_paise=product_row.cost_price_paise,
            stock=product_row.stock
        )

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
        product_row = self.to_productrow(product)
        with Session(engine) as session:
            session.add(
                product_row
            )
            session.commit()
        return self.from_productrow(product_row)

    def get(self, product_id: int) -> Product:
        product = None
        with Session(engine) as session:
            row = session.get(ProductRecord, product_id)
            if row is None:
                raise ProductNotFound(product_id)
            product = self.from_productrow(row)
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

    def list_pages(self, cursor: int | None, limit: int = 2) -> tuple[list[Product], int | None]:
        """Return a page and the ID cursor for the next page."""
        ordered_ids = sorted(self._products)
        if cursor is not None:
            ordered_ids = [product_id for product_id in ordered_ids if product_id > cursor]

        page_ids = ordered_ids[:limit]
        items = [self._products[product_id] for product_id in page_ids]
        next_cursor = page_ids[-1] if len(ordered_ids) > len(page_ids) else None
        return items, next_cursor


    def list_by_category(self, category: str) -> list[Product]:
        # Filtering on read means there's no second dict to keep in step
        # when a product changes category or is deleted.
        return [p for p in self._products.values() if p.category == category]

    def list_categories(self) -> list[str]:
        return sorted({p.category for p in self._products.values()})

    def name_exists(self, name: str) -> bool:
        return any(p.name == name for p in self._products.values())
