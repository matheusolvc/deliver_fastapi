from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from database.connection import get_db
from database.models import Item, ItemType, OrderItem, User
from schemas.schema import (
    ItemResponseSchema,
    ItemSchema,
    ItemTypeResponseSchema,
    ItemUpdateSchema,
)
from security import get_current_user

# ============================================================================
# IMPORTANTE:
# Diferente de `orders_router`, aqui NÃO passamos `dependencies=[...]` no
# APIRouter. Assim, as rotas GET permanecem públicas (sem necessidade de token),
# enquanto POST, PUT e DELETE recebem `current_user: User = Depends(get_current_user)`
# e validam `current_user.admin` explicitamente.
# ============================================================================
items_router = APIRouter(
    prefix="/items",
    tags=["items"],
)

DbSession = Annotated[Session, Depends(get_db)]


def save_and_refresh(db: Session, instance: Item) -> Item:
    """Persiste alterações no banco com rollback automático em caso de falha."""
    try:
        db.commit()
        db.refresh(instance)
        return instance
    except Exception:
        db.rollback()
        raise


def get_item_or_404(db: Session, item_id: int) -> Item:
    """Busca um item pelo ID carregando seu relacionamento `item_type`."""
    item = (
        db.query(Item)
        .options(joinedload(Item.item_type))
        .filter(Item.id == item_id)
        .first()
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found",
        )
    return item


def validate_item_type_exists(db: Session, type_id: Optional[int]) -> None:
    """Garante que a categoria (`type_id`) existe antes de vincular ao item."""
    if type_id is None:
        return
    item_type = db.query(ItemType).filter(ItemType.id == type_id).first()
    if item_type is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item type with id {type_id} not found",
        )


# ============================================================================
# ROTAS PÚBLICAS (Sem autenticação)
# ============================================================================


@items_router.get("/")
def list_items(
    db: DbSession,
    type_id: Optional[int] = Query(default=None, gt=0, description="Filtrar por ID da categoria"),
    only_available: bool = Query(default=False, description="Listar apenas itens disponíveis"),
):
    """Lista os itens do cardápio publicamente, com filtros opcionais."""
    query = db.query(Item).options(joinedload(Item.item_type))

    if type_id is not None:
        query = query.filter(Item.type_id == type_id)
    if only_available:
        query = query.filter(Item.available.is_(True))

    items = query.order_by(Item.id).all()
    return {
        "items": [ItemResponseSchema.model_validate(item) for item in items],
    }


@items_router.get("/types")
def list_item_types(db: DbSession):
    """Lista todas as categorias disponíveis em `item_types` (rota pública)."""
    types = db.query(ItemType).order_by(ItemType.id).all()
    return {
        "types": [ItemTypeResponseSchema.model_validate(t) for t in types],
    }


@items_router.get("/{item_id}")
def get_item(item_id: int, db: DbSession):
    """Retorna os detalhes de um item específico sem exigir autenticação."""
    item = get_item_or_404(db, item_id)
    return {
        "item": ItemResponseSchema.model_validate(item),
    }


# ============================================================================
# ROTAS RESTRITAS A ADMINISTRADORES (`Depends(get_current_user)` + `admin`)
# ============================================================================


@items_router.post("/", status_code=status.HTTP_201_CREATED)
def create_item(
    item_data: ItemSchema,
    db: DbSession,
    current_user: User = Depends(get_current_user),
):
    """Cadastra um novo item no cardápio (exclusivo para administradores)."""
    if not current_user.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create items",
        )

    validate_item_type_exists(db, item_data.type_id)

    new_item = Item(
        name=item_data.name,
        description=item_data.description,
        price=item_data.price,
        available=item_data.available,
        type_id=item_data.type_id,
    )
    db.add(new_item)
    save_and_refresh(db, new_item)

    created_item = get_item_or_404(db, new_item.id)
    return {
        "message": "Item created successfully",
        "item": ItemResponseSchema.model_validate(created_item),
    }


@items_router.put("/{item_id}")
def update_item(
    item_id: int,
    item_data: ItemUpdateSchema,
    db: DbSession,
    current_user: User = Depends(get_current_user),
):
    """Atualiza os dados de um item existente (exclusivo para administradores)."""
    if not current_user.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update items",
        )

    item = get_item_or_404(db, item_id)

    update_fields = item_data.model_dump(exclude_unset=True)
    if "type_id" in update_fields:
        validate_item_type_exists(db, update_fields["type_id"])

    for field, value in update_fields.items():
        setattr(item, field, value)

    save_and_refresh(db, item)
    updated_item = get_item_or_404(db, item.id)

    return {
        "message": f"Item {item.id} updated successfully",
        "item": ItemResponseSchema.model_validate(updated_item),
    }


@items_router.delete("/{item_id}")
def delete_item(
    item_id: int,
    db: DbSession,
    current_user: User = Depends(get_current_user),
):
    """Remove um item do cardápio (exclusivo para administradores)."""
    if not current_user.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete items",
        )

    item = get_item_or_404(db, item_id)

    # Evita erro de integridade caso o item já tenha sido usado em algum pedido histórico
    in_use = db.query(OrderItem).filter(OrderItem.item_id == item.id).first()
    if in_use is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item is linked to existing orders and cannot be deleted; mark it as unavailable instead",
        )

    try:
        db.delete(item)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item is linked to existing orders and cannot be deleted; mark it as unavailable instead",
        )

    return {
        "message": f"Item {item_id} deleted successfully",
    }