from datetime import datetime
from decimal import Decimal
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from database.models import OrderStatus


def _strip_if_str(value: Any) -> Any:
    return value.strip() if isinstance(value, str) else value


class UserSchema(BaseModel):
    """Schema de entrada para cadastro de usuários."""

    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(
        ...,
        min_length=5,
        max_length=120,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    password: str = Field(..., min_length=6, max_length=72)

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: Any) -> Any:
        return _strip_if_str(value)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: Any) -> Any:
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 bytes")
        return value


class UserResponseSchema(BaseModel):
    """Schema de saída pública do usuário (omite password_hash)."""

    id: int
    username: str
    email: str
    active: bool
    admin: bool

    model_config = ConfigDict(from_attributes=True)


class RefreshTokenSchema(BaseModel):
    """Schema de entrada para renovação do access_token."""

    refresh_token: str = Field(..., min_length=1)


class OrderItemSchema(BaseModel):
    """Schema de entrada para adicionar um item ao pedido."""

    item_id: int = Field(..., gt=0)
    quantity: int = Field(default=1, gt=0, le=100)


class OrderItemResponseSchema(BaseModel):
    """Schema de saída de cada item vinculado ao pedido."""

    id: int
    item_id: int
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderSchema(BaseModel):
    """Schema de entrada para criação de um pedido."""

    delivery_address: str = Field(..., min_length=5, max_length=255)

    @field_validator("delivery_address", mode="before")
    @classmethod
    def strip_delivery_address(cls, value: Any) -> Any:
        return _strip_if_str(value)


class OrderResponseSchema(BaseModel):
    """Schema de saída detalhada do pedido com sua lista de itens."""

    id: int
    user_id: int
    total_price: Decimal
    delivery_address: str
    status: OrderStatus
    items: list[OrderItemResponseSchema] = []
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ItemTypeResponseSchema(BaseModel):
    """Schema de saída para categorias/tipos de itens do cardápio."""

    id: int
    name: str
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ItemSchema(BaseModel):
    """Schema de entrada para cadastro de um novo item (apenas Admin)."""

    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    price: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    available: bool = Field(default=True)
    type_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("name", "description", mode="before")
    @classmethod
    def strip_optional_text(cls, value: Any) -> Any:
        return _strip_if_str(value)


class ItemUpdateSchema(BaseModel):
    """Schema de entrada para atualização parcial ou total de um item (apenas Admin)."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, max_length=255)
    price: Optional[Decimal] = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    available: Optional[bool] = None
    type_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("name", "description", mode="before")
    @classmethod
    def strip_optional_text(cls, value: Any) -> Any:
        return _strip_if_str(value)

    @field_validator("name", "price", "available")
    @classmethod
    def reject_null_for_required_fields(cls, value: Any, info: ValidationInfo) -> Any:
        if value is None:
            raise ValueError(f"{info.field_name} cannot be null")
        return value


class ItemResponseSchema(BaseModel):
    """Schema de saída completo de um item do cardápio com sua categoria."""

    id: int
    type_id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: Decimal
    available: bool
    item_type: Optional[ItemTypeResponseSchema] = None

    model_config = ConfigDict(from_attributes=True)
