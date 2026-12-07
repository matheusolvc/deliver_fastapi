import enum
from decimal import Decimal
from sqlalchemy import (
    Column, Integer, String, Boolean, Numeric,
    ForeignKey, DateTime, Enum as SQLEnum, func
)
from sqlalchemy.orm import relationship

from database.connection import Base

#### TABLES ####


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    DELIVERING = "delivering"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    active = Column(Boolean, default=True, nullable=False)
    admin = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    orders = relationship("Order", back_populates="user")

    def __init__(
        self,
        username: str,
        email: str,
        password_hash: str,
        active: bool = True,
        admin: bool = False,
    ):
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.active = active
        self.admin = admin


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    type_id = Column(Integer, ForeignKey("item_types.id"), nullable=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    available = Column(Boolean, default=True, nullable=False)
    
    item_type = relationship("ItemType", back_populates="items")

    def __init__(
        self,
        name: str,
        description: str | None,
        price: Decimal | float,
        available: bool = True,
        type_id: int | None = None,
    ):
        self.name = name
        self.description = description
        self.price = price
        self.available = available
        self.type_id = type_id


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False, default=0.00)
    delivery_address = Column(String(255), nullable=False)
    status = Column(
        SQLEnum(OrderStatus),
        default=OrderStatus.PENDING,
        nullable=False
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")

    def __init__(
        self,
        user_id: int,
        delivery_address: str,
        total_price: Decimal | float = 0.00,
        status: OrderStatus = OrderStatus.PENDING,
    ):
        self.user_id = user_id
        self.delivery_address = delivery_address
        self.total_price = total_price
        self.status = status


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    item = relationship("Item")

    def __init__(
        self,
        order_id: int,
        item_id: int,
        quantity: int,
        unit_price: Decimal | float,
    ):
        self.order_id = order_id
        self.item_id = item_id
        self.quantity = quantity
        self.unit_price = unit_price
        
        
class ItemType(Base):
    __tablename__ = "item_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)

    items = relationship("Item", back_populates="item_type")

    def __init__(self, name: str, description: str | None = None):
        self.name = name
        self.description = description