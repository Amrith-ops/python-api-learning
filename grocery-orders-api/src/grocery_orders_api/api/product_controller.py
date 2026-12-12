from fastapi import APIRouter, Response, Query
from grocery_orders_api.wiring.wiring import product_service
from grocery_orders_api.schemas.products import ProductCreate, ProductOut, ProductUpdate, ProductPage

product_router = APIRouter(prefix="/products",tags=["products"])

@product_router.post("",status_code=201, response_model=ProductOut)
def create_product(product_input: ProductCreate, response: Response):
    product = product_service.create_product(product_input)
    response.headers["Location"] = f"/products/{product.id}"
    return product

@product_router.get("", response_model=list[ProductOut])
def list_products(category: str | None = None):
    return product_service.list_products(category)

@product_router.get("/categories")
def list_categories():
    return product_service.list_categories()

@product_router.get("/page", response_model=ProductPage)
def list_page(
    limit: int = Query(default=2, ge=1, le=100),
    cursor: int | None = Query(default=None, ge=1),
):
    list_items, next_cursor = product_service.list_page(cursor, limit)
    return ProductPage(items=list_items, next_cursor=next_cursor)

@product_router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id:int):
    return product_service.get_product(product_id)

@product_router.patch("/{product_id}", response_model=ProductOut)
def update_product(product_id:int, product_update:ProductUpdate):
    return product_service.update_product(product_id, product_update)

@product_router.delete("/{product_id}")
def delete_product(product_id:int):
    return product_service.delete_product(product_id)