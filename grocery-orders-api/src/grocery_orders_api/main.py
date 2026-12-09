from fastapi import FastAPI, HTTPException,Response
from pydantic import BaseModel

class Product(BaseModel):
    name: str
    category: str
    price_paise: int

products: dict[int, dict] = {}
next_id = 1

app = FastAPI(title="grocery-orders-api", version="1.0.0")

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/products", status_code=201)
def create_product(product: Product, response: Response):
    global next_id
    pid,next_id = next_id, next_id + 1
    print(f"Creating product with id {pid}: {product}")
    products[pid] = {"id": pid, **product.model_dump()}
    response.headers["Location"] = f"/v1/products/{pid}"
    return products[pid]

def find_product(pid: int):
    product = products.get(pid)
    print(f"Finding product with id {pid}: {product}")
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/products/{pid}")
def get_product(pid: int):
    product = find_product(pid)
    return product

@app.get("/products")
def list_products(category: str | None = None, q: str | None = None, limit: int = 10):
    list_products = list(products.values())
    if category:
        list_products = [p for p in list_products if p["category"] == category]
    if q:
        list_products = [p for p in list_products if q.lower() in p["name"].lower()]
    return list_products[:limit]

@app.put("/products/{pid}")
def update_product(pid: int, product: Product):
    existing_product = find_product(pid)
    updated_product = product.model_dump(exclude_unset=True)
    print(f"Updating product with id {pid}: {updated_product}")
    existing_product.update(updated_product)
    return existing_product

@app.delete("/products/{pid}", status_code=204)
def delete_product(pid: int):
    product = find_product(pid)
    print(f"Deleting product with id {pid}: {product}")
    del products[pid]
    return Response(status_code=204)