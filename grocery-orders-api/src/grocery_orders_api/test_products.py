from fastapi.testclient import TestClient
from grocery_orders_api.main import app

client = TestClient(app)

def test_create_then_get():
    r = client.post("/products", json={
        "name": "Banana",
        "category": "fruit",
        "price_paise": 4000,
        "cost_price_paise": 3000,
        "stock": 40,
    })
    assert r.status_code == 201
    assert client.get(r.headers["location"]).status_code == 200

def test_missing_product_is_404():
    assert client.get("/products/9999").status_code == 404