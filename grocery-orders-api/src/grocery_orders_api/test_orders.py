from fastapi.testclient import TestClient
from grocery_orders_api.main import app

client = TestClient(app)

def test_cost_price_never_shown():
    r = client.post("/products", json={"name": "Milk", "category": "dairy",
                                           "price_paise": 3000, "cost_price_paise": 2500, "stock": 20})
    assert "cost_price_paise" not in r.json()
    assert all("cost_price_paise" not in p for p in client.get("/products").json())

def test_zero_quantity_is_422():
    r = client.post("/orders", json={"items_orders": [{"product_id": 1, "quantity": 0}]})
    assert r.status_code == 422
    assert "quantity" in r.json()["detail"][0]["loc"]