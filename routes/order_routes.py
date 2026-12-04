from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Order, OrderStatus
from schemas.schema import OrderSchema

orders_router = APIRouter(prefix="/orders", tags=["orders"])

@orders_router.get("/")
async def orders():
    return {"message": "Access to orders route"}

@orders_router.post("/")
async def create_order(order: OrderSchema, db: Session = Depends(get_db)):
    new_order = Order(
        user_id=order.user_id,
        total_price=order.total_price,
        delivery_address=order.delivery_address,
        status=order.status or OrderStatus.PENDING,
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return {"message": "Order created successfully", "order": new_order}

@orders_router.get("/{order_id}")
async def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"order": order}