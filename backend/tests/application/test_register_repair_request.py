from datetime import UTC, datetime

import pytest

from app.application.dto.repair_request import RegisterRepairRequestCommand
from app.application.errors import DeviceConflictError, InvalidPhoneNumberError
from app.application.use_cases.register_repair_request import RegisterRepairRequest
from app.domain.entities.customer import Customer
from app.domain.entities.device import Device
from app.domain.entities.repair_request import RepairRequest
from app.domain.enums import DeviceCategory, RepairRequestStatus


class InMemoryCustomerRepository:
    def __init__(self) -> None:
        self.items: dict[str, Customer] = {}
        self.next_id = 1

    def get_by_phone_number(self, phone_number: str) -> Customer | None:
        return self.items.get(phone_number)

    def add(self, customer: Customer) -> Customer:
        customer.customer_id = self.next_id
        self.next_id += 1
        self.items[customer.phone_number] = customer
        return customer


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self.items: list[Device] = []
        self.next_id = 1

    def get_by_customer_and_serial_number(
        self,
        customer_id: int,
        serial_number: str,
    ) -> Device | None:
        return next(
            (
                device
                for device in self.items
                if device.customer_id == customer_id
                and device.serial_number == serial_number
            ),
            None,
        )

    def add(self, device: Device) -> Device:
        device.device_id = self.next_id
        self.next_id += 1
        self.items.append(device)
        return device


class InMemoryRepairRequestRepository:
    def __init__(self) -> None:
        self.items: list[RepairRequest] = []
        self.next_id = 1

    def add(self, repair_request: RepairRequest) -> RepairRequest:
        repair_request.request_id = self.next_id
        self.next_id += 1
        self.items.append(repair_request)
        return repair_request


class InMemoryUnitOfWork:
    def __init__(self) -> None:
        self.customers = InMemoryCustomerRepository()
        self.devices = InMemoryDeviceRepository()
        self.repair_requests = InMemoryRepairRequestRepository()
        self.committed = False
        self.rolled_back = False

    def __enter__(self) -> "InMemoryUnitOfWork":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        if exc_type is not None:
            self.rollback()
        return False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True


def make_command(
    *,
    phone_number: str = "09123456789",
    full_name: str = "Ali Ahmadi",
    serial_number: str | None = "ABC123456",
    model: str = "ThinkPad T14",
    brand: str | None = "Lenovo",
) -> RegisterRepairRequestCommand:
    return RegisterRepairRequestCommand(
        full_name=full_name,
        phone_number=phone_number,
        device_category=DeviceCategory.LAPTOP,
        model=model,
        problem_description="The laptop does not turn on.",
        brand=brand,
        serial_number=serial_number,
    )


def make_use_case(
    unit_of_work: InMemoryUnitOfWork,
    *,
    tracking_code: str = "GT-8F2K-92PX",
) -> RegisterRepairRequest:
    return RegisterRepairRequest(
        lambda: unit_of_work,
        tracking_code_factory=lambda: tracking_code,
        clock=lambda: datetime(2026, 12, 7, 12, 0, tzinfo=UTC),
    )


def test_registers_customer_device_and_repair_request() -> None:
    unit_of_work = InMemoryUnitOfWork()

    result = make_use_case(unit_of_work).execute(make_command())

    assert result.tracking_code == "GT-8F2K-92PX"
    assert result.status is RepairRequestStatus.REGISTERED
    assert result.created_at == datetime(2026, 12, 7, 12, 0, tzinfo=UTC)
    assert len(unit_of_work.customers.items) == 1
    assert len(unit_of_work.devices.items) == 1
    assert len(unit_of_work.repair_requests.items) == 1
    assert unit_of_work.customers.items["+989123456789"].full_name == "Ali Ahmadi"
    assert unit_of_work.committed is True
    assert unit_of_work.rolled_back is False


def test_reuses_customer_and_matching_serialized_device() -> None:
    unit_of_work = InMemoryUnitOfWork()
    first_use_case = make_use_case(
        unit_of_work,
        tracking_code="GT-8F2K-92PX",
    )
    first_use_case.execute(make_command())

    result = make_use_case(
        unit_of_work,
        tracking_code="GT-7D3M-4Q9R",
    ).execute(
        make_command(full_name="A Different Name")
    )

    assert result.tracking_code == "GT-7D3M-4Q9R"
    assert len(unit_of_work.customers.items) == 1
    assert len(unit_of_work.devices.items) == 1
    assert len(unit_of_work.repair_requests.items) == 2
    assert unit_of_work.customers.items["+989123456789"].full_name == "Ali Ahmadi"


def test_creates_a_new_device_when_serial_number_is_missing() -> None:
    unit_of_work = InMemoryUnitOfWork()

    make_use_case(unit_of_work).execute(make_command(serial_number=None))
    make_use_case(
        unit_of_work,
        tracking_code="GT-7D3M-4Q9R",
    ).execute(make_command(serial_number=None))

    assert len(unit_of_work.customers.items) == 1
    assert len(unit_of_work.devices.items) == 2
    assert len(unit_of_work.repair_requests.items) == 2


def test_conflicting_details_for_existing_serial_raise_conflict() -> None:
    unit_of_work = InMemoryUnitOfWork()
    make_use_case(unit_of_work).execute(make_command())

    with pytest.raises(DeviceConflictError):
        make_use_case(
            unit_of_work,
            tracking_code="GT-7D3M-4Q9R",
        ).execute(make_command(model="ThinkPad X1"))

    assert len(unit_of_work.repair_requests.items) == 1
    assert unit_of_work.rolled_back is True


def test_invalid_phone_number_raises_application_error() -> None:
    unit_of_work = InMemoryUnitOfWork()

    with pytest.raises(InvalidPhoneNumberError):
        make_use_case(unit_of_work).execute(
            make_command(phone_number="not-a-phone-number")
        )

    assert unit_of_work.committed is False
    assert unit_of_work.rolled_back is False
