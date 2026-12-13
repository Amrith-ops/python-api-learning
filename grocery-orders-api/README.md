# Grocery Orders API

A FastAPI learning project that demonstrates request validation, Pydantic schemas,
layered architecture, shared in-memory repositories, and HTTP error handling.

## Learning Notes

These notes are the important lessons from building this API.

### FastAPI and Pydantic

- A path parameter name in the route must match the argument name in the handler.
- Pydantic converts the JSON body into a Python object and performs validation.
- If the body has JSON, the handler accepts a Pydantic model as an argument.
- Pydantic automatically returns `422 Unprocessable Entity` for invalid input.
- A Pydantic response model controls the fields returned to the client. Internal
  fields such as `cost_price_paise` are not exposed.
- FastAPI normally converts a returned Python object into JSON. It is not necessary
  to build the response JSON manually.
- Successful handlers do not need to set a status code explicitly when the route
  decorator already defines it.
- Query filters are regular function arguments that are not included in the path.
  For example, `category: str | None = None` receives `?category=Fruits`.

### Layered Design

- **Handler/controller:** receives HTTP input and returns HTTP output.
- **Schema:** validates external input and shapes external output.
- **Service:** contains business rules.
- **Repository:** stores and retrieves data without applying business rules.
- **Model:** represents the internal domain data.

```mermaid
flowchart LR
    C[Client] -->|JSON| F[FastAPI]
    F -->|Pydantic validation| H[Handler]
    H --> S[Service]
    S --> R[Repository]
    R --> D[(In-memory store)]
    D --> R --> S --> H
    H -->|Pydantic response schema| F
    F -->|JSON| C
```

### Dependency Wiring

The repository and service objects are passed into the objects that need them.
This is manual dependency wiring and is done once in
`src/grocery_orders_api/wiring/wiring.py`.

Why it matters:

- If a class creates its own repository, another class may receive a different
  in-memory store.
- Creating the repository inside each request can also lose data between requests.
- The product and order services must receive the same `ProductRepository` instance
  so an order can see products created by the product service.

```mermaid
flowchart TB
    W[wiring.py] --> PR[(one shared ProductRepository)]
    W --> OR[(OrderRepository)]
    W --> PS[ProductService]
    W --> OS[OrderService]
    PS --> PR
    OS --> PR
    OS --> OR
```

Later, FastAPI `Depends` or a dependency container can replace the manual wiring.
It is useful to understand manual wiring first because it makes the shared object
relationship visible.

### Error Handling

Domain exceptions should represent business problems, not HTTP details. They are
raised in the service or repository and allowed to travel upward without being
silently caught.

FastAPI exception handlers in `main.py` convert the domain exceptions to HTTP
responses:

| Exception family | HTTP status | Examples |
| --- | --- | --- |
| `NotFound` | `404` | `ProductNotFound`, `OrderNotFound`, `CategoryNotFound` |
| `Conflict` | `409` | `ProductAlreadyExists`, `OutOfStock`, `InvalidOrderStatus` |
| Pydantic validation | `422` | Invalid or missing request fields |
| Unhandled exception | `500` | Unexpected application bugs |

```mermaid
flowchart BT
    R["Repository raises ProductNotFound"] --> S["Service lets it pass"]
    S --> H["Handler lets it pass"]
    H --> F["FastAPI chooses a NotFound handler"]
    F --> N["404 JSON response"]
```

### Input and Output Models

- Internal models describe what the application stores, including fields used
  internally.
- `ProductCreate` describes the JSON accepted when creating a product.
- `ProductUpdate` describes optional fields accepted by a partial update.
- `ProductOut` describes the safe fields returned to a client.

Keeping input and output schemas separate prevents a client from controlling
internal data and prevents internal data from leaking accidentally.

### Engine vs. Session

SQLAlchemy separates database connection management from ORM work:

| Job | Engine | Session |
|---|---|---|
| How many | One per database, shared by the whole app | One per operation or request |
| Lives | As long as the app runs | Inside one `with` block |
| Knows | URL, driver, and SQL dialect | `ProductRecord` and other ORM objects |
| Connections | Opens and pools connections, then hands them out | Borrows a connection and returns it |
| Your rows | Knows nothing about them | Tracks added and changed rows |
| SQL | Sends SQL down the wire | Writes `INSERT` or `UPDATE` statements from rows |
| Commit | No role of its own | `commit()` saves changes; `rollback()` undoes them |

The engine is like a desk of available phone lines. The session is one
conversation that borrows a line for as long as the conversation lasts.

```python
engine = create_engine(
    "postgresql+psycopg://grocery:grocery@localhost:5432/grocery"
)

with Session(engine) as session:
    session.add(product_row)
    session.commit()
```

The engine owns the database connection pool and lifetime. The session owns
the unit of work: it tracks `ProductRecord` objects, creates SQL from their
state, and commits or rolls back the transaction.

### Cursor Pagination

The product page endpoint uses **keyset pagination**:

```text
GET /products/page?limit=2
GET /products/page?limit=2&cursor=2
```

The `cursor` is the ID of the last product in the previous page. The repository
keeps product IDs sorted and selects only IDs greater than the cursor:

```python
ordered_ids = sorted(self._products)
ordered_ids = [product_id for product_id in ordered_ids if product_id > cursor]
page_ids = ordered_ids[:limit]
```

This avoids offset pagination and uses the product ID generated by
`ProductRepository` as the stable position:

```json
{
  "items": [
    {
      "id": 1,
      "name": "Banana",
      "category": "Fruits",
      "price_paise": 4000,
      "stock": 40
    }
  ],
  "next_cursor": 1
}
```

`next_cursor` is `null` when no later products remain. Pass it back unchanged
as the `cursor` query parameter for the next page.

## Features

- Create and retrieve products
- List products or filter them by category
- Validate incoming JSON with Pydantic
- Hide internal fields such as `cost_price_paise`
- Return consistent `404` and `409` responses for domain errors
- Store data in memory for the lifetime of the server process

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)

## Getting Started

From Windows PowerShell, run the API with the project script:

```powershell
.\start-api.ps1
```

The script locates `uv` even when it is not in the current PATH and runs
`uv sync` before starting FastAPI.

To use a different address or port:

```powershell
.\start-api.ps1 -HostAddress 0.0.0.0 -Port 8080
```

You can also run the equivalent command manually:

```powershell
uv run uvicorn grocery_orders_api.main:app --reload
```

Open:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json
- Health check: http://127.0.0.1:8000/health

## API

### Health check

```http
GET /health
```

Response:

```json
{
  "status": "ok"
}
```

### Create a product

```http
POST /products
Content-Type: application/json
```

Request body:

```json
{
  "name": "Banana",
  "category": "Fruits",
  "price_paise": 4000,
  "cost_price_paise": 3000,
  "stock": 40
}
```

Successful response (`201 Created`):

```json
{
  "id": 1,
  "name": "Banana",
  "category": "Fruits",
  "price_paise": 4000,
  "stock": 40
}
```

The response includes a `Location: /products/{id}` header.

### List products

```http
GET /products
GET /products?category=Fruits
```

### Get a product

```http
GET /products/{product_id}
```

### List categories

```http
GET /products/categories
```

### Update a product

```http
PATCH /products/{product_id}
Content-Type: application/json
```

The request body contains only the fields that should change.

### Delete a product

```http
DELETE /products/{product_id}
```

## Order API

### Create an order

```http
POST /orders
Content-Type: application/json
```

```json
{
  "customer_id": 101,
  "items_orders": [
    {
      "product_id": 1,
      "quantity": 2
    }
  ]
}
```

The response includes a `Location: /orders/{id}` header.

### Get an order

```http
GET /orders/{order_id}
```

### List a customer's orders

```http
GET /orders?customer_id=101
```

### Ship an order

```http
POST /orders/{order_id}/ship
```

Only pending or paid orders can be shipped.

### Cancel an order

```http
POST /orders/{order_id}/cancel
```

Cancelling a pending or paid order restores each product's stock. Shipped or
already cancelled orders cannot be cancelled.

## Request Validation

Pydantic validates request bodies and query values before a handler runs.

| Field | Validation |
| --- | --- |
| `name` | 1-100 characters |
| `category` | At least 1 character |
| `price_paise` | Greater than 0 |
| `cost_price_paise` | Greater than 0 |
| `stock` | 0 or greater |

Invalid request data returns `422 Unprocessable Entity`.

## Errors

| Situation | HTTP status |
| --- | --- |
| Product or category not found | `404 Not Found` |
| Product name already exists | `409 Conflict` |
| Invalid request body or field | `422 Unprocessable Entity` |

## Project Structure

```text
src/grocery_orders_api/
├── api/
│   └── product_controller.py  # FastAPI routes
├── models/
│   └── products.py            # Internal product model
├── repository/
│   └── product_repository.py  # In-memory storage
├── schemas/
│   └── products.py            # Pydantic input and output models
├── services/
│   └── product_service.py     # Product business rules
├── wiring/
│   └── wiring.py              # Creates and connects shared objects
├── errors/
│   └── errors.py              # Domain exceptions
└── main.py                    # Application setup and error handlers
```

## Request Flow

```text
HTTP request
    -> FastAPI route
    -> Pydantic schema validation
    -> Product service
    -> Product repository
    -> In-memory store
    -> Pydantic response schema
    -> HTTP response
```

The service contains business rules. The repository only stores and retrieves
data. The API handler translates HTTP requests and responses. Domain exceptions
are registered in `main.py` and converted to HTTP status codes.

## Testing

Run the test suite:

```powershell
uv run pytest -q
```
