"""add item_types table and type_id to items

Revision ID: 9f3c1a2b4d8e
Revises: 66dbb2b8746a
Create Date: 2026-12-05 15:05:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9f3c1a2b4d8e'
down_revision: Union[str, Sequence[str], None] = '66dbb2b8746a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Cria a tabela item_types e adiciona type_id em items (compatível com SQLite)."""
    op.create_table(
        'item_types',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_item_types_name'), 'item_types', ['name'], unique=True)

    with op.batch_alter_table('items', schema=None) as batch_op:
        batch_op.add_column(sa.Column('type_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            'fk_items_type_id_item_types',
            'item_types',
            ['type_id'],
            ['id'],
        )


def downgrade() -> None:
    """Remove a coluna type_id de items e exclui a tabela item_types."""
    with op.batch_alter_table('items', schema=None) as batch_op:
        batch_op.drop_constraint('fk_items_type_id_item_types', type_='foreignkey')
        batch_op.drop_column('type_id')

    op.drop_index(op.f('ix_item_types_name'), table_name='item_types')
    op.drop_table('item_types')