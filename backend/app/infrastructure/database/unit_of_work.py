from types import TracebackType
from typing import Literal, Self

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.application.errors import TrackingCodeConflictError
from app.application.ports.repair_request import (
    CustomerRepository,
    DeviceRepository,
    RepairRequestRepository,
)
from app.infrastructure.database.repositories import (
    SqlAlchemyCustomerRepository,
    SqlAlchemyDeviceRepository,
    SqlAlchemyRepairRequestRepository,
)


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


class SqlAlchemyUnitOfWork:
    """One SQLAlchemy Session and transaction shared by all repositories."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory
        self._session: Session | None = None
        self._committed = False
        self.customers: CustomerRepository
        self.devices: DeviceRepository
        self.repair_requests: RepairRequestRepository

    def __enter__(self) -> Self:
        self._session = self._session_factory()
        self._committed = False
        self.customers = SqlAlchemyCustomerRepository(self._session)
        self.devices = SqlAlchemyDeviceRepository(self._session)
        self.repair_requests = SqlAlchemyRepairRequestRepository(self._session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> Literal[False]:
        try:
            if exc_type is not None or not self._committed:
                self.rollback()
        finally:
            if self._session is not None:
                self._session.close()
                self._session = None
        return False

    def commit(self) -> None:
        session = self._require_session()
        try:
            session.commit()
        except IntegrityError as exc:
            if _is_tracking_code_unique_violation(exc):
                raise TrackingCodeConflictError(
                    "Generated tracking code already exists."
                ) from exc
            raise
        self._committed = True

    def rollback(self) -> None:
        if self._session is not None:
            self._session.rollback()
        self._committed = False

    def _require_session(self) -> Session:
        if self._session is None:
            raise RuntimeError("Unit of work has not been entered.")
        return self._session
