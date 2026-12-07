from datetime import UTC, datetime, timedelta

import pytest

from app.domain.entities.repair_request import RepairRequest
from app.domain.enums import RepairRequestStatus


def create_valid_request() -> RepairRequest:
    return RepairRequest(
        customer_id=1,
        device_id=1,
        tracking_code="GT-8F2K-92PX",
        problem_description="Laptop does not turn on.",
        current_status=RepairRequestStatus.REGISTERED,
        submitted_at=datetime.now(UTC),
    )


def test_create_valid_repair_request() -> None:
    request = create_valid_request()

    assert request.customer_id == 1
    assert request.device_id == 1
    assert request.current_status == RepairRequestStatus.REGISTERED


@pytest.mark.parametrize("customer_id", [0, -1])
def test_reject_invalid_customer_id(customer_id: int) -> None:
    with pytest.raises(ValueError, match="Customer ID"):
        RepairRequest(
            customer_id=customer_id,
            device_id=1,
            tracking_code="GT-8F2K-92PX",
            problem_description="Laptop does not turn on.",
            current_status=RepairRequestStatus.REGISTERED,
            submitted_at=datetime.now(UTC),
        )


@pytest.mark.parametrize("device_id", [0, -1])
def test_reject_invalid_device_id(device_id: int) -> None:
    with pytest.raises(ValueError, match="Device ID"):
        RepairRequest(
            customer_id=1,
            device_id=device_id,
            tracking_code="GT-8F2K-92PX",
            problem_description="Laptop does not turn on.",
            current_status=RepairRequestStatus.REGISTERED,
            submitted_at=datetime.now(UTC),
        )


@pytest.mark.parametrize(
    "tracking_code",
    [
        "INVALID",
        "GT-1234-5678",
        "gt-8f2k-92px",
        "GT-8F2K-91PX",
    ],
)
def test_reject_invalid_tracking_code(tracking_code: str) -> None:
    with pytest.raises(ValueError, match="tracking code"):
        RepairRequest(
            customer_id=1,
            device_id=1,
            tracking_code=tracking_code,
            problem_description="Laptop does not turn on.",
            current_status=RepairRequestStatus.REGISTERED,
            submitted_at=datetime.now(UTC),
        )


@pytest.mark.parametrize("description", ["", " ", "   "])
def test_reject_empty_problem_description(description: str) -> None:
    with pytest.raises(ValueError, match="description"):
        RepairRequest(
            customer_id=1,
            device_id=1,
            tracking_code="GT-8F2K-92PX",
            problem_description=description,
            current_status=RepairRequestStatus.REGISTERED,
            submitted_at=datetime.now(UTC),
        )


def test_reject_invalid_status() -> None:
    with pytest.raises(TypeError, match="status"):
        RepairRequest(
            customer_id=1,
            device_id=1,
            tracking_code="GT-8F2K-92PX",
            problem_description="Laptop does not turn on.",
            current_status="RECEIVED",  # type: ignore[arg-type]
            submitted_at=datetime.now(UTC),
        )


def test_reject_updated_at_before_submitted_at() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValueError, match="Updated time"):
        RepairRequest(
            customer_id=1,
            device_id=1,
            tracking_code="GT-8F2K-92PX",
            problem_description="Laptop does not turn on.",
            current_status=RepairRequestStatus.REGISTERED,
            submitted_at=now,
            updated_at=now - timedelta(minutes=1),
        )
