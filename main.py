# uvicorn main:app --reload
from fastapi import FastAPI
from routes.auth_routes import auth_router
from routes.order_routes import orders_router
from routes.item_routes import items_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(orders_router)
app.include_router(items_router)