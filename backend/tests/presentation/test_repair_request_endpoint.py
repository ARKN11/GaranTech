from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.application.dto.repair_request import (
    RegisterRepairRequestCommand,
    RegisterRepairRequestResult,
)
from app.application.errors import DeviceConflictError
from app.application.use_cases.register_repair_request import RegisterRepairRequest
from app.domain.enums import DeviceCategory, RepairRequestStatus
from app.infrastructure.database.session import make_engine, make_session_factory
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.main import app
from app.presentation.api.dependencies import (
    get_register_repair_request,
    get_unit_of_work_factory,
)


class StubRegisterRepairRequest:
    def __init__(self) -> None:
        self.command: RegisterRepairRequestCommand | None = None

    def execute(
        self,
        command: RegisterRepairRequestCommand,
    ) -> RegisterRepairRequestResult:
        self.command = command
        return RegisterRepairRequestResult(
            tracking_code="GT-8F2K-92PX",
            status=RepairRequestStatus.REGISTERED,
            created_at=datetime(2026, 12, 7, 12, 0, tzinfo=UTC),
        )


@pytest.fixture
def client() -> TestClient:
    stub = StubRegisterRepairRequest()
    app.dependency_overrides[get_register_repair_request] = lambda: stub
    yield TestClient(app)
    app.dependency_overrides.clear()


def valid_payload() -> dict[str, object]:
    return {
        "full_name": "Ali Ahmadi",
        "phone_number": "09123456789",
        "device": {
            "device_type": "LAPTOP",
            "brand": "Lenovo",
            "model": "ThinkPad T14",
            "serial_number": "ABC123456",
        },
        "problem_description": "The laptop does not turn on.",
    }


def test_register_repair_request_returns_created_response(
    client: TestClient,
) -> None:
    response = client.post("/api/v1/requests", json=valid_payload())

    assert response.status_code == 201
    assert response.json() == {
        "message": "Request registered successfully.",
        "tracking_code": "GT-8F2K-92PX",
        "status": "REGISTERED",
        "created_at": "2026-12-07T12:00:00Z",
    }

    stub = app.dependency_overrides[get_register_repair_request]()
    assert isinstance(stub, StubRegisterRepairRequest)
    assert stub.command == RegisterRepairRequestCommand(
        full_name="Ali Ahmadi",
        phone_number="09123456789",
        device_category=DeviceCategory.LAPTOP,
        brand="Lenovo",
        model="ThinkPad T14",
        serial_number="ABC123456",
        problem_description="The laptop does not turn on.",
    )


def test_register_repair_request_rejects_invalid_payload(
    client: TestClient,
) -> None:
    payload = valid_payload()
    payload["device"] = {"device_type": "TABLET", "model": "iPad"}

    response = client.post("/api/v1/requests", json=payload)

    assert response.status_code == 422


def test_register_repair_request_maps_device_conflict_to_409() -> None:
    def raise_conflict() -> RegisterRepairRequest:
        class ConflictUseCase:
            def execute(self, command: RegisterRepairRequestCommand) -> None:
                raise DeviceConflictError

        return ConflictUseCase()  # type: ignore[return-value]

    app.dependency_overrides[get_register_repair_request] = raise_conflict
    try:
        response = TestClient(app).post(
            "/api/v1/requests",
            json=valid_payload(),
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.json() == {"detail": "Resource conflict."}


def test_register_repair_request_returns_503_when_database_is_unavailable(
    tmp_path,
) -> None:
    missing_database = tmp_path / "missing-directory" / "unavailable.db"
    engine = make_engine(f"sqlite:///{missing_database.as_posix()}")
    session_factory = make_session_factory(engine)
    app.dependency_overrides[get_unit_of_work_factory] = (
        lambda: lambda: SqlAlchemyUnitOfWork(session_factory)
    )
    try:
        response = TestClient(app).post(
            "/api/v1/requests",
            json=valid_payload(),
        )
    finally:
        app.dependency_overrides.clear()
        engine.dispose()

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database service is temporarily unavailable."
    }
