from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.application.use_cases.register_repair_request import RegisterRepairRequest
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import Customer, Device, RepairRequest
from app.infrastructure.database.session import make_engine, make_session_factory
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.main import app
from app.presentation.api.dependencies import (
    get_register_repair_request,
    get_unit_of_work_factory,
)


@pytest.fixture
def database_client(
    tmp_path: Path,
) -> Iterator[tuple[TestClient, sessionmaker[Session]]]:
    engine = make_engine(f"sqlite:///{(tmp_path / 'integration.db').as_posix()}")
    Base.metadata.create_all(engine)
    session_factory = make_session_factory(engine)
    app.dependency_overrides[get_unit_of_work_factory] = (
        lambda: lambda: SqlAlchemyUnitOfWork(session_factory)
    )
    try:
        with TestClient(app) as client:
            yield client, session_factory
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _valid_payload() -> dict[str, object]:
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


def _count(session_factory: sessionmaker[Session], model: type[Base]) -> int:
    with session_factory() as session:
        return session.scalar(select(func.count()).select_from(model)) or 0


def test_registration_persists_customer_device_and_request(
    database_client: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, session_factory = database_client

    response = client.post("/api/v1/requests", json=_valid_payload())

    assert response.status_code == 201
    assert response.json()["status"] == "REGISTERED"
    assert response.json()["tracking_code"].startswith("GT-")
    assert _count(session_factory, Customer) == 1
    assert _count(session_factory, Device) == 1
    assert _count(session_factory, RepairRequest) == 1


def test_registration_reuses_customer_and_device(
    database_client: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, session_factory = database_client
    first = client.post("/api/v1/requests", json=_valid_payload())
    second_payload = _valid_payload()
    second_payload["full_name"] = "A Different Name"
    second = client.post("/api/v1/requests", json=second_payload)

    assert first.status_code == 201
    assert second.status_code == 201
    assert _count(session_factory, Customer) == 1
    assert _count(session_factory, Device) == 1
    assert _count(session_factory, RepairRequest) == 2

    with session_factory() as session:
        customer = session.scalar(select(Customer))
        assert customer is not None
        assert customer.full_name == "Ali Ahmadi"


def test_device_conflict_does_not_create_another_request(
    database_client: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, session_factory = database_client
    first = client.post("/api/v1/requests", json=_valid_payload())
    conflicting_payload = _valid_payload()
    conflicting_payload["device"]["model"] = "ThinkPad X1"  # type: ignore[index]
    second = client.post("/api/v1/requests", json=conflicting_payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert _count(session_factory, Customer) == 1
    assert _count(session_factory, Device) == 1
    assert _count(session_factory, RepairRequest) == 1


def test_tracking_code_collision_rolls_back_and_retries(
    database_client: tuple[TestClient, sessionmaker[Session]],
) -> None:
    client, session_factory = database_client
    first = client.post("/api/v1/requests", json=_valid_payload())
    assert first.status_code == 201
    existing_code = first.json()["tracking_code"]

    candidates = iter([existing_code, "GT-7D3M-4Q9R"])
    use_case = RegisterRepairRequest(
        lambda: SqlAlchemyUnitOfWork(session_factory),
        tracking_code_factory=lambda: next(candidates),
    )
    app.dependency_overrides[get_register_repair_request] = lambda: use_case
    second_payload = _valid_payload()
    second_payload["phone_number"] = "09123456780"
    second = client.post("/api/v1/requests", json=second_payload)

    assert second.status_code == 201
    assert second.json()["tracking_code"] == "GT-7D3M-4Q9R"
    assert _count(session_factory, Customer) == 2
    assert _count(session_factory, Device) == 2
    assert _count(session_factory, RepairRequest) == 2
