from fastapi import FastAPI
from routers import restaurants, menu_items, orders
from database import create_db_and_tables

app = FastAPI(title="🍕 Food & Restaurant API")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.include_router(restaurants.router)
app.include_router(menu_items.router)
app.include_router(orders.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Food API! 🍕"}