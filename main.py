
from fastapi import FastAPI
from database import engine, Base
from models import Product, Customer, Sale, Repair, Warranty

from routers import products, customers, sales, repairs, warranties

app = FastAPI(
    title="Mobile Shop Management API",
    description="Complete Mobile Shop Management System",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(products.router)
app.include_router(customers.router)
app.include_router(sales.router)
app.include_router(repairs.router)
app.include_router(warranties.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Mobile Shop Management API",
        "status": "Running Successfully"
    }
