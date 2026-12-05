from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Order, OrderStatus, User
from schemas.schema import OrderSchema
from security import get_current_user

orders_router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    dependencies=[Depends(get_current_user)],
)


@orders_router.get("/")
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.admin:
        orders = db.query(Order).all()
    else:
        orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    return {"orders": orders}


@orders_router.post("/", status_code=status.HTTP_201_CREATED)
def create_order(
    order: OrderSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_order = Order(
        user_id=current_user.id,
        total_price=order.total_price,
        delivery_address=order.delivery_address,
        status=OrderStatus.PENDING,
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return {"message": "Order created successfully", "order": new_order}


@orders_router.get("/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if not current_user.admin and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order",
        )

    return {"order": order}