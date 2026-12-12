from fastapi.testclient import TestClient
from grocery_orders_api.main import app
from grocery_orders_api.repository.product_repository import ProductRepository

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

def test_list_categories():
    client.post("/products", json={
        "name": "Apple",
        "category": "Fruits",
        "price_paise": 3000,
        "cost_price_paise": 2000,
        "stock": 20,
    })
    assert "Fruits" in client.get("/products/categories").json()

def test_cursor_pagination_uses_product_ids():
    products = ProductRepository()
    for name in ("Banana", "Apple", "Carrot"):
        products.add(
            name=name,
            category="Food",
            price_paise=100,
            cost_price_paise=50,
            stock=10,
        )

    first_items, first_cursor = products.list_pages(cursor=None, limit=2)
    assert [item.id for item in first_items] == [1, 2]
    assert first_cursor == 2

    second_items, second_cursor = products.list_pages(cursor=first_cursor, limit=2)
    assert [item.id for item in second_items] == [3]
    assert second_cursor is None