# alembic/versions/b6cccc9c5254_initial_schema.py (fragmento — autogenerada,
# el archivo completo tiene un op.create_table() por cada una de las siete
# tablas de app/infrastructure/db/models.py)
"""initial schema

Revision ID: b6cccc9c5254
Revises: 
Create Date: 2026-11-29 12:19:43.142265

"""
from alembic import op
import sqlalchemy as sa

revision = 'b6cccc9c5254'
down_revision = None


def upgrade() -> None:
    op.create_table('blacklisted_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('jti', sa.String(length=36), nullable=False),
        sa.Column('blacklisted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_blacklisted_tokens_jti'), 'blacklisted_tokens', ['jti'], unique=True)
    # ... un op.create_table()/op.create_index() por cada tabla:
    # categories, users, products, orders, order_items, password_reset_tokens


def downgrade() -> None:
    op.drop_table('order_items')
    op.drop_table('products')
    op.drop_index(op.f('ix_password_reset_tokens_token_hash'), table_name='password_reset_tokens')
    op.drop_table('password_reset_tokens')
    op.drop_table('orders')
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    op.drop_table('categories')
    op.drop_index(op.f('ix_blacklisted_tokens_jti'), table_name='blacklisted_tokens')
    op.drop_table('blacklisted_tokens')