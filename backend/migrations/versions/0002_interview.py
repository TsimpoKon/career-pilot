from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"

def upgrade():
    op.add_column("applications", sa.Column("interview_at", sa.DateTime(timezone=True), nullable=True))

def downgrade():
    with op.batch_alter_table("applications") as batch:
        batch.drop_column("interview_at")
