"""add raw_items table safely

Revision ID: d2f0607dcac2
Revises: 0001
Create Date: 2025-11-06
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'd2f0607dcac2'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade():
    # Create raw_items table without touching existing ones
    op.create_table(
        'raw_items',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('source', sa.String(), nullable=False),
        sa.Column('url', sa.String(), nullable=True),
        sa.Column('raw_text', sa.Text(), nullable=False),
        sa.Column('raw_metadata', sa.JSON(), nullable=True),
        sa.Column('fetched_at', sa.DateTime(), server_default=sa.text('now()')),
    )


def downgrade():
    # Safe rollback if needed
    op.drop_table('raw_items')
