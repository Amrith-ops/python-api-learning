from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from grocery_orders_api.repository.product_repository import ProductRepository
from grocery_orders_api.repository.order_repository import OrderRepository

class UnitOfWork:
    def __init__(self,session_maker: sessionmaker, product_repository : ProductRepository, order_repository: OrderRepository):
        self.session_maker = session_maker
        self.product_repository = product_repository
        self.order_repository = order_repository

    def __enter__(self):
        self.session : Session = self.session_maker()
        self.products = self.product_repository(self.session)
        self.orders = self.order_repository(self.session)
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.session.commit()
        else:
            self.session.rollback()
        self.session.close()

        