from fastapi import APIRouter

orders_router = APIRouter(prefix="/orders", tags=["orders"])

@orders_router.get("/")
async def orders():
    return {"message": "Access to orders route"}