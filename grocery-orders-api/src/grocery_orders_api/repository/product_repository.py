from sqlalchemy import create_engine, select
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

    def __init__(self, session: Session):
        self._products: dict[int, Product] = {}
        self.session = session
        self._next_id = 1

    def to_productrow(self,product: Product):
        return ProductRecord(
            name = product.name,
            category = product.category,
            price_paise = product.price_paise,
            cost_price_paise = product.cost_price_paise,
            stock = product.stock
        )

    def from_productrow(self,product_row: ProductRecord) -> Product:
        return Product(
            id = product_row.id,
            name = product_row.name,
            category = product_row.category,
            price_paise=product_row.price_paise,
            cost_price_paise=product_row.cost_price_paise,
            stock=product_row.stock
        )

    def add(self, name: str, category: str, price_paise: int,
            cost_price_paise: int, stock: int) -> Product:
        product = Product(
            id=0,
            name=name,
            category=category,
            price_paise=price_paise,
            cost_price_paise=cost_price_paise,
            stock=stock,
        )
        product_row = self.to_productrow(product)
        with Session(engine) as session:
            session.add(product_row)
            session.commit()
            session.refresh(product_row)
            return self.from_productrow(product_row)

    def get(self, product_id: int) -> Product:
        with Session(engine) as session:
            row = session.get(ProductRecord, product_id)
            if row is None:
                raise ProductNotFound(product_id)
            return self.from_productrow(row)

    def save(self, product: Product) -> Product:        
        with Session(engine) as session:
            row = session.get(ProductRecord, product.id)
            if row is None:
                raise ProductNotFound(product.id)
            row.name = product.name
            row.category = product.category
            row.price_paise = product.price_paise
            row.cost_price_paise = product.cost_price_paise
            row.stock = product.stock
            # session.commit()
            # session.refresh(row)
            return self.from_productrow(row)

    def delete(self, product_id: int) -> None:
        with Session(engine) as session:
            row = session.get(ProductRecord, product_id)
            if row is None:
                raise ProductNotFound(product_id)
            session.delete(row)
            session.commit()

    def list_all(self) -> list[Product]:
        with Session(engine) as session:
            statement = select(ProductRecord).order_by(ProductRecord.id)
            product_rows = session.scalars(statement).all()
            return [
                self.from_productrow(product_row)
                for product_row in product_rows
            ]


    def list_pages(self, cursor: int | None, limit: int = 2) -> tuple[list[Product], int|None]:
        statement = select(ProductRecord).order_by(ProductRecord.id)
        if cursor is not None:
            statement = statement.where(ProductRecord.id > cursor)
        statement = statement.limit(limit + 1)

        with Session(engine) as session:
            product_records = session.scalars(statement).all()

        has_next_page = len(product_records) > limit
        page_records = product_records[:limit]
        next_cursor = page_records[-1].id if has_next_page and page_records else None
        products = [self.from_productrow(record) for record in page_records]
        return products, next_cursor



    def list_by_category(self, category: str) -> list[Product]:
        statement = (
            select(ProductRecord)
            .where(ProductRecord.category == category)
            .order_by(ProductRecord.id)
        )
        with Session(engine) as session:
            product_records = session.scalars(statement).all()
        return [
            self.from_productrow(product_record)
            for product_record in product_records
        ]

    def list_categories(self) -> list[str]:
        statement = (
            select(ProductRecord.category)
            .distinct()
            .order_by(ProductRecord.category)
        )
        with Session(engine) as session:
            categories = session.scalars(statement).all()
        return list(categories)

    def name_exists(self, name: str) -> bool:
        return any(p.name == name for p in self._products.values())
