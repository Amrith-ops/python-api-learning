from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class ProductRecord(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    category: Mapped[str] = mapped_column(index=True)
    price_paise: Mapped[int]
    cost_price_paise: Mapped[int]
    stock: Mapped[int]
    barcode: Mapped[str | None] = mapped_column(nullable=True)