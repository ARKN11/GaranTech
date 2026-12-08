"""Create Feature 01 customer, device and repair request tables."""
import sqlalchemy as sa

from alembic import op

revision = "0001_feature01"
down_revision = None
branch_labels = None
depends_on = None

REQUEST_STATUSES = (
    "REGISTERED", "RECEIVED", "INSPECTED", "AWAITING_CUSTOMER_DECISION",
    "READY_FOR_REPAIR", "IN_REPAIR", "COMPLETED", "CANCELLED",
)


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("customer_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("phone_number", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("length(trim(full_name)) > 0", name="ck_customers_full_name_nonempty"),
        sa.CheckConstraint("length(trim(phone_number)) > 0", name="ck_customers_phone_nonempty"),
        sa.PrimaryKeyConstraint("customer_id"),
        sa.UniqueConstraint("phone_number"),
    )
    op.create_table(
        "devices",
        sa.Column("device_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("customer_id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=10), nullable=False),
        sa.Column("brand", sa.String(length=100), nullable=True),
        sa.Column("model", sa.String(length=150), nullable=False),
        sa.Column("serial_number", sa.String(length=100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("category IN ('MOBILE', 'LAPTOP')", name="ck_devices_category"),
        sa.CheckConstraint("length(trim(model)) > 0", name="ck_devices_model_nonempty"),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.customer_id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("device_id"),
        sa.UniqueConstraint("device_id", "customer_id", name="uq_devices_device_customer"),
    )
    op.create_index(
        "uq_devices_customer_serial_not_null", "devices", ["customer_id", "serial_number"],
        unique=True, sqlite_where=sa.text("serial_number IS NOT NULL"),
    )
    op.create_table(
        "repair_requests",
        sa.Column("request_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tracking_code", sa.String(length=40), nullable=False),
        sa.Column("customer_id", sa.Integer(), nullable=False),
        sa.Column("device_id", sa.Integer(), nullable=False),
        sa.Column("initial_description", sa.Text(), nullable=False),
        sa.Column("current_status", sa.String(length=40), server_default=sa.text("'REGISTERED'"), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancellation_reason", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "current_status IN (" + ", ".join(repr(s) for s in REQUEST_STATUSES) + ")",
            name="ck_repair_requests_current_status",
        ),
        sa.CheckConstraint("length(trim(tracking_code)) > 0", name="ck_repair_requests_tracking_nonempty"),
        sa.CheckConstraint("length(trim(initial_description)) > 0", name="ck_repair_requests_description_nonempty"),
        sa.CheckConstraint("current_status != 'CANCELLED' OR cancelled_at IS NOT NULL", name="ck_repair_requests_cancelled_at_required"),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.customer_id"], ondelete="RESTRICT", name="fk_repair_requests_customer"),
        sa.ForeignKeyConstraint(
            ["device_id", "customer_id"], ["devices.device_id", "devices.customer_id"],
            ondelete="RESTRICT", name="fk_repair_requests_device_customer",
        ),
        sa.PrimaryKeyConstraint("request_id"),
        sa.UniqueConstraint("tracking_code"),
    )
    op.create_index("ix_repair_requests_customer_id", "repair_requests", ["customer_id"])
    op.create_index("ix_repair_requests_device_id", "repair_requests", ["device_id"])


def downgrade() -> None:
    op.drop_index("ix_repair_requests_device_id", table_name="repair_requests")
    op.drop_index("ix_repair_requests_customer_id", table_name="repair_requests")
    op.drop_table("repair_requests")
    op.drop_index("uq_devices_customer_serial_not_null", table_name="devices")
    op.drop_table("devices")
    op.drop_table("customers")
