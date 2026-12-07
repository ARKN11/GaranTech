from types import TracebackType
from typing import Literal, Protocol, Self

from app.application.ports.repair_request import (
    CustomerRepository,
    DeviceRepository,
    RepairRequestRepository,
)


class UnitOfWork(Protocol):
    customers: CustomerRepository
    devices: DeviceRepository
    repair_requests: RepairRequestRepository

    def __enter__(self) -> Self:
        """Open the unit of work and expose repositories bound to one transaction."""

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> Literal[False] | None:
        """Roll back when an exception leaves the context."""

    def commit(self) -> None:
        """Commit all changes made through this unit of work."""

    def rollback(self) -> None:
        """Roll back all changes made through this unit of work."""
