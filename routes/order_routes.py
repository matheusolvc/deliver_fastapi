
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Order, OrderStatus, User
from schemas.schema import OrderResponseSchema, OrderSchema
from security import get_current_user


# -------------------------
# Router configuration
# -------------------------

orders_router = APIRouter(
    prefix="/orders",
    tags=["orders"],
    dependencies=[Depends(get_current_user)],
)


FINAL_ORDER_STATUSES = {OrderStatus.COMPLETED, OrderStatus.CANCELLED}


# -------------------------
# Helper functions
# -------------------------

def get_order_or_404(db: Session, order_id: int) -> Order:
    order = db.query(Order).filter(Order.id == order_id).first()

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    return order


def check_order_permission(
    order: Order,
    current_user: User,
    action: str = "access",
) -> None:
    if not current_user.admin and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Not authorized to {action} this order",
        )


def save_order(db: Session, order: Order) -> Order:
    try:
        db.commit()
        db.refresh(order)
        return order
    except Exception:
        db.rollback()
        raise


# -------------------------
# Endpoints
# -------------------------

@orders_router.get("/")
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Order)

    if not current_user.admin:
        query = query.filter(Order.user_id == current_user.id)

    return {"orders": [OrderResponseSchema.model_validate(o) for o in query.all()]}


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
    save_order(db, new_order)

    return {
        "message": "Order created successfully",
        "order": OrderResponseSchema.model_validate(new_order),
    }


@orders_router.get("/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = get_order_or_404(db, order_id)
    check_order_permission(order, current_user)

    return {"order": OrderResponseSchema.model_validate(order)}


@orders_router.post("/cancel/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = get_order_or_404(db, order_id)
    check_order_permission(order, current_user, "cancel")

    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending orders can be canceled",
        )

    order.status = OrderStatus.CANCELLED
    save_order(db, order)

    return {
        "message": f"Order {order.id} canceled successfully",
        "order": OrderResponseSchema.model_validate(order),
    }


@orders_router.put("/update_status/{order_id}")
def update_order_status(
    order_id: int,
    new_status: OrderStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update order status",
        )

    order = get_order_or_404(db, order_id)

    if order.status in FINAL_ORDER_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change status of a {order.status.value} order",
        )

    order.status = new_status
    save_order(db, order)

    return {
        "message": f"Order {order.id} status updated to {new_status.value}",
        "order": OrderResponseSchema.model_validate(order),
    }
