from fastapi.testclient import TestClient
from grocery_orders_api.main import app

client = TestClient(app)

def test_cost_price_never_shown():
    r = client.post("/products", json={"name": "Milk", "category": "dairy",
                                           "price_paise": 3000, "cost_price_paise": 2500, "stock": 20})
    assert "cost_price_paise" not in r.json()
    assert all("cost_price_paise" not in p for p in client.get("/products").json())

def test_zero_quantity_is_422():
    r = client.post("/orders", json={
        "customer_id": 1,
        "items_orders": [{"product_id": 1, "quantity": 0}],
    })
    assert r.status_code == 422
    assert "quantity" in r.json()["detail"][0]["loc"]

def test_create_list_get_ship_and_cancel_order():
    product = client.post("/products", json={
        "name": "Test Order Banana",
        "category": "Fruits",
        "price_paise": 4000,
        "cost_price_paise": 3000,
        "stock": 10,
    })
    assert product.status_code == 201

    created = client.post("/orders", json={
        "customer_id": 101,
        "items_orders": [{"product_id": product.json()["id"], "quantity": 2}],
    })
    assert created.status_code == 201
    assert created.headers["location"] == f"/orders/{created.json()['id']}"

    order_id = created.json()["id"]
    assert client.get(f"/orders/{order_id}").status_code == 200
    assert client.get("/orders?customer_id=101").json()[0]["id"] == order_id

    assert client.post(f"/orders/{order_id}/ship").json()["status"] == "shipped"
    cancelled = client.post(f"/orders/{order_id}/cancel")
    assert cancelled.status_code == 409