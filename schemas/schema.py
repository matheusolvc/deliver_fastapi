from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class UserSchema(BaseModel):
    username: str
    email: str
    password: str
    active: Optional[bool] = True
    admin: Optional[bool] = False

    class Config:
        from_attributes = True


class UserResponseSchema(BaseModel):
    id: int
    username: str
    email: str
    active: bool
    admin: bool

    class Config:
        from_attributes = True


class OrderSchema(BaseModel):
    total_price: Decimal
    delivery_address: str

    class Config:
        from_attributes = True