from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.application.errors import TrackingCodeConflictError
from app.domain.entities.customer import Customer as CustomerEntity
from app.domain.entities.device import Device as DeviceEntity
from app.domain.entities.repair_request import RepairRequest as RepairRequestEntity
from app.domain.enums import DeviceCategory
from app.infrastructure.database.models import (
    Customer as CustomerModel,
)
from app.infrastructure.database.models import (
    Device as DeviceModel,
)
from app.infrastructure.database.models import (
    RepairRequest as RepairRequestModel,
)


def _as_utc(value: datetime) -> datetime:
    """Interpret SQLite's naive timestamps as UTC and normalize aware values."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def _is_tracking_code_unique_violation(error: IntegrityError) -> bool:
    original = error.orig
    diagnostic = getattr(original, "diag", None)
    constraint_name = getattr(diagnostic, "constraint_name", None)
    if constraint_name in {
        "uq_repair_requests_tracking_code",
        "repair_requests_tracking_code_key",
    }:
        return True

    message = str(original).lower()
    return (
        "repair_requests.tracking_code" in message
        or ("unique constraint failed" in message and "tracking_code" in message)
    )


class SqlAlchemyCustomerRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_phone_number(self, phone_number: str) -> CustomerEntity | None:
        statement = select(CustomerModel).where(
            CustomerModel.phone_number == phone_number
        )
        model = self._session.scalar(statement)
        if model is None:
            return None
        return CustomerEntity(
            customer_id=model.customer_id,
            full_name=model.full_name,
            phone_number=model.phone_number,
            created_at=_as_utc(model.created_at),
        )

    def add(self, customer: CustomerEntity) -> CustomerEntity:
        model = CustomerModel(
            full_name=customer.full_name,
            phone_number=customer.phone_number,
            created_at=customer.created_at,
        )
        self._session.add(model)
        self._session.flush()
        customer.customer_id = model.customer_id
        return customer


class SqlAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_customer_and_serial_number(
        self,
        customer_id: int,
        serial_number: str,
    ) -> DeviceEntity | None:
        statement = select(DeviceModel).where(
            DeviceModel.customer_id == customer_id,
            DeviceModel.serial_number == serial_number,
        )
        model = self._session.scalar(statement)
        if model is None:
            return None
        return DeviceEntity(
            device_id=model.device_id,
            customer_id=model.customer_id,
            category=DeviceCategory(model.category),
            brand=model.brand,
            model=model.model,
            serial_number=model.serial_number,
            created_at=_as_utc(model.created_at),
        )

    def add(self, device: DeviceEntity) -> DeviceEntity:
        model = DeviceModel(
            customer_id=device.customer_id,
            category=device.category.value,
            brand=device.brand,
            model=device.model,
            serial_number=device.serial_number,
            created_at=device.created_at,
        )
        self._session.add(model)
        self._session.flush()
        device.device_id = model.device_id
        return device


class SqlAlchemyRepairRequestRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, repair_request: RepairRequestEntity) -> RepairRequestEntity:
        model = RepairRequestModel(
            customer_id=repair_request.customer_id,
            device_id=repair_request.device_id,
            tracking_code=repair_request.tracking_code,
            initial_description=repair_request.problem_description,
            current_status=repair_request.current_status.value,
            submitted_at=repair_request.submitted_at,
            updated_at=repair_request.updated_at or repair_request.submitted_at,
        )
        self._session.add(model)
        try:
            self._session.flush()
        except IntegrityError as exc:
            if _is_tracking_code_unique_violation(exc):
                raise TrackingCodeConflictError(
                    "Generated tracking code already exists."
                ) from exc
            raise
        repair_request.request_id = model.request_id
        repair_request.updated_at = _as_utc(model.updated_at)
        return repair_request
