from fastapi import FastAPI

from fusion_backend.database import initialize_database, seed_database
from fusion_backend.routers import invoice_router, payment_router
from fusion_backend.routers import supplier_router

app = FastAPI(
    title="Simulated Oracle Fusion ERP API",
    description="Local ERP REST API for AI Agent integration",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    initialize_database()
    seed_database()


app.include_router(invoice_router.router)
app.include_router(payment_router.router)
app.include_router(supplier_router.router)


@app.get("/")
def home():
    return {
        "message": "Simulated Oracle Fusion ERP API is running",
        "status": "active"
    }