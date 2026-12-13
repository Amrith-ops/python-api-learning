from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class ProductRecord(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[int]
    category: Mapped[str]
    price_paise: Mapped[int]
    cost_price_paise: Mapped[int]
    stock: Mapped[int]