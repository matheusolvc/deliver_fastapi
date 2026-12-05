from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from database.models import OrderStatus


class UserSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(
        ...,
        min_length=5,
        max_length=120,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(..., min_length=6, max_length=72)

    @field_validator("username", "email", mode="before")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 bytes")
        return value


class UserResponseSchema(BaseModel):
    id: int
    username: str
    email: str
    active: bool
    admin: bool

    model_config = ConfigDict(from_attributes=True)


class RefreshTokenSchema(BaseModel):
    refresh_token: str = Field(..., min_length=1)


class OrderSchema(BaseModel):
    total_price: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    delivery_address: str = Field(..., min_length=5, max_length=255)

    @field_validator("delivery_address", mode="before")
    @classmethod
    def strip_delivery_address(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


class OrderResponseSchema(BaseModel):
    id: int
    user_id: int
    total_price: Decimal
    delivery_address: str
    status: OrderStatus
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
