"""BL-0008: exclusão lógica de grupos sem outros membros."""
from alembic import op
import sqlalchemy as sa
revision = '20261126_0009'
down_revision = '20261126_0008'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('groups', sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True))


def downgrade():
    op.drop_column('groups', 'deleted_at')
