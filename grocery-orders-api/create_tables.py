from sqlalchemy import create_engine
from grocery_orders_api.orm.product_record import Base
import grocery_orders_api.orm.order_record

engine = create_engine(
    "postgresql+psycopg://grocery:grocery@localhost:5432/grocery",
    echo=True,
)
Base.metadata.create_all(engine)