from fastapi import APIRouter,Response
from grocery_orders_api.wiring.wiring import product_service
from grocery_orders_api.schemas.products import ProductCreate, ProductOut

product_router = APIRouter(prefix="/v1/products",tags=["products"])

@product_router.post("",status_code=201, response_model=ProductOut)
def create_product(product_input: ProductCreate, response: Response):
    product = product_service.create_product(product_input)
    response.headers["Location"] = f"/v1/products/{product.id}"
    return response

@product_router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id:int):
    return product_service.get_product(product_id)
