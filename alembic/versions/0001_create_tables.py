"""create base tables

Revision ID: 0001
Revises: 
Create Date: 2025-10-21 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'clients',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('contact_email', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'))
    )
    op.create_table(
        'findings',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('client_id', sa.String(), sa.ForeignKey('clients.id'), nullable=False),
        sa.Column('source', sa.String(), nullable=False),
        sa.Column('title', sa.String(), nullable=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('dedup_hash', sa.String(), nullable=False),
        sa.Column('score', sa.Float(), default=0.0),
        sa.Column('status', sa.String(), server_default='new'),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'))
    )
    op.create_index(op.f('ix_findings_dedup_hash'), 'findings', ['dedup_hash'])

def downgrade():
    op.drop_index(op.f('ix_findings_dedup_hash'), table_name='findings')
    op.drop_table('findings')
    op.drop_table('clients')
