from typing import Protocol

from app.domain.entities.customer import Customer
from app.domain.entities.device import Device
from app.domain.entities.repair_request import RepairRequest


class CustomerRepository(Protocol):
    def get_by_phone_number(self, phone_number: str) -> Customer | None:
        """Return the customer with this canonical phone number, if present."""

    def add(self, customer: Customer) -> Customer:
        """Persist a customer and return it with its generated ID populated."""


class DeviceRepository(Protocol):
    def get_by_customer_and_serial_number(
        self,
        customer_id: int,
        serial_number: str,
    ) -> Device | None:
        """Find a serialized device owned by the given customer."""

    def add(self, device: Device) -> Device:
        """Persist a device and return it with its generated ID populated."""


class RepairRequestRepository(Protocol):
    def add(self, repair_request: RepairRequest) -> RepairRequest:
        """Persist a new repair request and return it with its generated ID populated."""
