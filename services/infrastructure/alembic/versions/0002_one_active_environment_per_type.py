"""one active environment per type

Revision ID: 3b7d5e1a2c64
Revises: 8f3a1c2e9b40
Create Date: 2026-10-31 00:00:00.000000

Fails loudly (rather than silently picking a winner) if the table already
contains two non-destroyed environments of the same type: that state means
two Terraform runs may have targeted the same state file and needs a human.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '3b7d5e1a2c64'
down_revision: Union[str, Sequence[str], None] = '8f3a1c2e9b40'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

INDEX = 'uq_environments_one_active_per_type'


def upgrade() -> None:
    op.create_index(
        INDEX,
        'environments',
        ['environment_type'],
        unique=True,
        postgresql_where=sa.text("status != 'destroyed'"),
        sqlite_where=sa.text("status != 'destroyed'"),
    )


def downgrade() -> None:
    op.drop_index(INDEX, table_name='environments')
