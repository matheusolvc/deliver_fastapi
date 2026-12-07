from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from database.connection import get_db
from database.models import Order, OrderStatus, User, Item, OrderItem
from schemas.schema import OrderResponseSchema, OrderSchema, OrderItemSchema
from security import get_current_user


orders_router = APIRouter(prefix="/orders", tags=["orders"], dependencies=[Depends(get_current_user)])


ALLOWED_STATUS_TRANSITIONS = {
    OrderStatus.PENDING: {
        OrderStatus.PREPARING,
        OrderStatus.DELIVERING,
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.PREPARING: {
        OrderStatus.DELIVERING,
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.DELIVERING: {
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}


def get_order_or_404(db: Session, order_id: int) -> Order:
    order = (
        db.query(Order)
        .options(selectinload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    return order


def ensure_order_pending(order: Order, action: str = "modified") -> None:
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Only pending orders can be {action}",
        )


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

def recalculate_order_total(order: Order) -> None:
    order.total_price = sum(
        (Decimal(str(oi.unit_price)) * oi.quantity for oi in order.items),
        Decimal("0.00"),
    )

@orders_router.get("/")
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Order).options(selectinload(Order.items))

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
        total_price=Decimal("0.00"),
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
    ensure_order_pending(order, "canceled")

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
    allowed_next = ALLOWED_STATUS_TRANSITIONS[order.status]

    if not allowed_next:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change status of a {order.status.value} order",
        )

    if new_status == order.status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order is already {new_status.value}",
        )

    if new_status not in allowed_next:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot transition order from {order.status.value} to {new_status.value}",
        )

    if (
        order.status == OrderStatus.PENDING
        and new_status != OrderStatus.CANCELLED
        and not order.items
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot advance an order without items",
        )

    order.status = new_status
    save_order(db, order)

    return {
        "message": f"Order {order.id} status updated to {new_status.value}",
        "order": OrderResponseSchema.model_validate(order),
    }
    
@orders_router.post("/{order_id}/items", status_code=status.HTTP_201_CREATED)
def add_item_to_order(
    order_id: int,
    item_data: OrderItemSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = get_order_or_404(db, order_id)
    check_order_permission(order, current_user, "modify")
    ensure_order_pending(order)

    item = db.query(Item).filter(Item.id == item_data.item_id).first()
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )

    if not item.available:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item is currently unavailable",
        )

    existing_order_item = next(
        (oi for oi in order.items if oi.item_id == item.id),
        None,
    )

    if existing_order_item:
        existing_order_item.quantity += item_data.quantity
        existing_order_item.unit_price = item.price
    else:
        new_order_item = OrderItem(
            order_id=order.id,
            item_id=item.id,
            quantity=item_data.quantity,
            unit_price=item.price,
        )
        order.items.append(new_order_item)

    recalculate_order_total(order)
    save_order(db, order)

    return {
        "message": f"Item {item.name} added to order {order.id}",
        "order": OrderResponseSchema.model_validate(order),
    }


@orders_router.delete("/{order_id}/items/{item_id}")
def remove_item_from_order(
    order_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = get_order_or_404(db, order_id)
    check_order_permission(order, current_user, "modify")
    ensure_order_pending(order)

    order_item = next(
        (oi for oi in order.items if oi.item_id == item_id),
        None,
    )
    if order_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in this order",
        )

    order.items.remove(order_item)
    recalculate_order_total(order)
    save_order(db, order)

    return {
        "message": f"Item {item_id} removed from order {order.id}",
        "order": OrderResponseSchema.model_validate(order),
    }
