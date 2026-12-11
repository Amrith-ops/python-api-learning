# Grocery Orders API

A FastAPI learning project that demonstrates request validation, Pydantic schemas,
layered architecture, shared in-memory repositories, and HTTP error handling.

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

Run the API from the project directory:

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
