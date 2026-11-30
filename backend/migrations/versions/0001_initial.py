from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None

def upgrade():
    op.create_table("users", sa.Column("id", sa.Integer, primary_key=True), sa.Column("email", sa.String(254), nullable=False, unique=True), sa.Column("password", sa.String(255), nullable=False))
    op.create_table("applications", sa.Column("id", sa.Integer, primary_key=True), sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False), sa.Column("company", sa.String(150), nullable=False), sa.Column("position", sa.String(150), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("applied_on", sa.Date, nullable=False), sa.Column("notes", sa.Text, nullable=False))
    op.create_index("ix_applications_user_id", "applications", ["user_id"])

def downgrade():
    op.drop_table("applications")
    op.drop_table("users")
