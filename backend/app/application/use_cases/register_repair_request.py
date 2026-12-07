from collections.abc import Callable
from datetime import UTC, datetime

from app.application.dto.repair_request import (
    RegisterRepairRequestCommand,
    RegisterRepairRequestResult,
)
from app.application.errors import (
    DeviceConflictError,
    InvalidPhoneNumberError,
    TrackingCodeConflictError,
    TrackingCodeGenerationError,
)
from app.application.ports.unit_of_work import UnitOfWork
from app.domain.entities.customer import Customer
from app.domain.entities.device import Device
from app.domain.entities.repair_request import RepairRequest
from app.domain.enums import RepairRequestStatus
from app.domain.value_objects.phone_number import normalize_phone_number
from app.domain.value_objects.tracking_code import generate_tracking_code


class RegisterRepairRequest:
    """Register a repair request without depending on HTTP or persistence details."""

    MAX_TRACKING_CODE_ATTEMPTS = 3

    def __init__(
        self,
        unit_of_work_factory: Callable[[], UnitOfWork],
        *,
        tracking_code_factory: Callable[[], str] = generate_tracking_code,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._tracking_code_factory = tracking_code_factory
        self._clock = clock

    def execute(
        self,
        command: RegisterRepairRequestCommand,
    ) -> RegisterRepairRequestResult:
        try:
            phone_number = normalize_phone_number(command.phone_number)
        except ValueError as exc:
            raise InvalidPhoneNumberError("Invalid phone number.") from exc

        for attempt in range(self.MAX_TRACKING_CODE_ATTEMPTS):
            try:
                return self._execute_once(command, phone_number)
            except TrackingCodeConflictError as exc:
                if attempt == self.MAX_TRACKING_CODE_ATTEMPTS - 1:
                    raise TrackingCodeGenerationError(
                        "Could not generate a unique tracking code."
                    ) from exc

        raise TrackingCodeGenerationError("Could not generate a unique tracking code.")

    def _execute_once(
        self,
        command: RegisterRepairRequestCommand,
        phone_number: str,
    ) -> RegisterRepairRequestResult:
        with self._unit_of_work_factory() as unit_of_work:
            now = self._clock()

            customer = unit_of_work.customers.get_by_phone_number(phone_number)
            if customer is None:
                customer = unit_of_work.customers.add(
                    Customer(
                        full_name=command.full_name,
                        phone_number=phone_number,
                        created_at=now,
                    )
                )

            if customer.customer_id is None:
                raise RuntimeError("Customer repository did not populate customer_id.")

            device = self._get_or_create_device(
                unit_of_work=unit_of_work,
                command=command,
                customer_id=customer.customer_id,
                created_at=now,
            )

            if device.device_id is None:
                raise RuntimeError("Device repository did not populate device_id.")

            tracking_code = self._tracking_code_factory()
            repair_request = RepairRequest(
                customer_id=customer.customer_id,
                device_id=device.device_id,
                tracking_code=tracking_code,
                problem_description=command.problem_description,
                current_status=RepairRequestStatus.REGISTERED,
                submitted_at=now,
            )
            unit_of_work.repair_requests.add(repair_request)
            unit_of_work.commit()

            return RegisterRepairRequestResult(
                tracking_code=tracking_code,
                status=RepairRequestStatus.REGISTERED,
                created_at=now,
            )

    @staticmethod
    def _get_or_create_device(
        *,
        unit_of_work: UnitOfWork,
        command: RegisterRepairRequestCommand,
        customer_id: int,
        created_at: datetime,
    ) -> Device:
        if command.serial_number is None:
            return unit_of_work.devices.add(
                Device(
                    customer_id=customer_id,
                    category=command.device_category,
                    brand=command.brand,
                    model=command.model,
                    serial_number=None,
                    created_at=created_at,
                )
            )

        existing_device = unit_of_work.devices.get_by_customer_and_serial_number(
            customer_id,
            command.serial_number,
        )
        if existing_device is not None:
            details_match = (
                existing_device.category == command.device_category
                and existing_device.brand == command.brand
                and existing_device.model == command.model
            )
            if not details_match:
                raise DeviceConflictError(
                    "The serial number is already registered with different device details."
                )
            return existing_device

        return unit_of_work.devices.add(
            Device(
                customer_id=customer_id,
                category=command.device_category,
                brand=command.brand,
                model=command.model,
                serial_number=command.serial_number,
                created_at=created_at,
            )
        )
