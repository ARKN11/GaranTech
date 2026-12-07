from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base


def utc_now() -> datetime:
    """Return an aware UTC datetime. SQLite stores it as an ISO-like value."""
    return datetime.now(timezone.utc)


REQUEST_STATUSES = (
    "REGISTERED",
    "RECEIVED",
    "INSPECTED",
    "AWAITING_CUSTOMER_DECISION",
    "READY_FOR_REPAIR",
    "IN_REPAIR",
    "COMPLETED",
    "CANCELLED",
)


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    # Normalization to E.164 is owned by Backend. This column stores the canonical string.
    phone_number: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    devices: Mapped[list[Device]] = relationship(back_populates="customer")
    repair_requests: Mapped[list[RepairRequest]] = relationship(
        back_populates="customer", foreign_keys="RepairRequest.customer_id"
    )

    __table_args__ = (
        CheckConstraint("length(trim(full_name)) > 0", name="ck_customers_full_name_nonempty"),
        CheckConstraint("length(trim(phone_number)) > 0", name="ck_customers_phone_nonempty"),
    )


class Device(Base):
    __tablename__ = "devices"

    device_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("customers.customer_id", ondelete="RESTRICT"), nullable=False
    )
    category: Mapped[str] = mapped_column(String(10), nullable=False)
    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str] = mapped_column(String(150), nullable=False)
    serial_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)

    customer: Mapped[Customer] = relationship(back_populates="devices")
    repair_requests: Mapped[list[RepairRequest]] = relationship(
        back_populates="device", foreign_keys="RepairRequest.device_id"
    )

    # The composite unique key is the parent key referenced by RepairRequest's composite FK.
    __table_args__ = (
        CheckConstraint("category IN ('MOBILE', 'LAPTOP')", name="ck_devices_category"),
        CheckConstraint("length(trim(model)) > 0", name="ck_devices_model_nonempty"),
        UniqueConstraint("device_id", "customer_id", name="uq_devices_device_customer"),
        Index(
            "uq_devices_customer_serial_not_null",
            "customer_id",
            "serial_number",
            unique=True,
            sqlite_where=text("serial_number IS NOT NULL"),
        ),
    )


class RepairRequest(Base):
    __tablename__ = "repair_requests"

    request_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tracking_code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    customer_id: Mapped[int] = mapped_column(Integer, nullable=False)
    device_id: Mapped[int] = mapped_column(Integer, nullable=False)
    initial_description: Mapped[str] = mapped_column(Text, nullable=False)
    current_status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="REGISTERED", server_default=text("'REGISTERED'")
    )
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancellation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    customer: Mapped[Customer] = relationship(back_populates="repair_requests")
    device: Mapped[Device] = relationship(
        back_populates="repair_requests", overlaps="customer,repair_requests"
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["customer_id"], ["customers.customer_id"], ondelete="RESTRICT",
            name="fk_repair_requests_customer",
        ),
        ForeignKeyConstraint(
            ["device_id", "customer_id"],
            ["devices.device_id", "devices.customer_id"],
            ondelete="RESTRICT",
            name="fk_repair_requests_device_customer",
        ),
        CheckConstraint(
            "current_status IN (" + ", ".join(repr(s) for s in REQUEST_STATUSES) + ")",
            name="ck_repair_requests_current_status",
        ),
        CheckConstraint(
            "length(trim(tracking_code)) > 0", name="ck_repair_requests_tracking_nonempty"
        ),
        CheckConstraint(
            "length(trim(initial_description)) > 0", name="ck_repair_requests_description_nonempty"
        ),
        CheckConstraint(
            "current_status != 'CANCELLED' OR cancelled_at IS NOT NULL",
            name="ck_repair_requests_cancelled_at_required",
        ),
        Index("ix_repair_requests_customer_id", "customer_id"),
        Index("ix_repair_requests_device_id", "device_id"),
    )
