"""BL-0008: marcadores técnicos de identidade removida."""
from alembic import op
import sqlalchemy as sa
revision = '20261126_0008'
down_revision = '20261111_0007'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('deleted_identities',
        sa.Column('subject_hash', sa.String(64), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False, unique=True),
        sa.Column('deleted_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))


def downgrade():
    op.drop_table('deleted_identities')
