from fastapi import FastAPI, Request
from fastapi.responses import Response, JSONResponse
from grocery_orders_api.api.product_controller import product_router
from grocery_orders_api.api.order_controller import order_router
from grocery_orders_api.errors.errors import Conflict, NotFound

app = FastAPI(title="grocery-orders-api",version="1.0.0")

app.include_router(product_router)
app.include_router(order_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.exception_handler(Conflict)
def conflict(request: Request, exc: Conflict):
    return JSONResponse(status_code=409, content={"detail": exc.message})

@app.exception_handler(NotFound)
def not_found(request: Request, exc: NotFound):
    return JSONResponse(status_code=404, content={"detail": exc.message})


