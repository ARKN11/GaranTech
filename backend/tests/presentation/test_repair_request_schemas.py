from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.domain.enums import DeviceCategory, RepairRequestStatus
from app.presentation.schemas.repair_request import (
    DeviceInput,
    RegisterRepairRequestInput,
    RegisterRepairRequestOutput,
)


def test_valid_laptop_request() -> None:
    request = RegisterRepairRequestInput(
        full_name="Ali Ahmadi",
        phone_number="09123456789",
        device={
            "device_type": "LAPTOP",
            "brand": "Lenovo",
            "model": "ThinkPad T14",
            "serial_number": "ABC123456",
        },
        problem_description="The laptop does not turn on.",
    )

    assert request.full_name == "Ali Ahmadi"
    assert request.device.device_type == DeviceCategory.LAPTOP
    assert request.device.brand == "Lenovo"
    assert request.device.model == "ThinkPad T14"


def test_valid_mobile_request() -> None:
    device = DeviceInput(
        device_type="MOBILE",
        model="iPhone 15",
    )

    assert device.device_type == DeviceCategory.MOBILE
    assert device.brand is None
    assert device.serial_number is None


def test_invalid_device_type_is_rejected() -> None:
    with pytest.raises(ValidationError):
        DeviceInput(
            device_type="TABLET",
            model="iPad",
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("full_name", "   "),
        ("problem_description", "   "),
        ("phone_number", "   "),
    ],
)
def test_empty_required_fields_are_rejected(
    field: str,
    value: str,
) -> None:
    payload = {
        "full_name": "Ali Ahmadi",
        "phone_number": "09123456789",
        "device": {
            "device_type": "LAPTOP",
            "model": "ThinkPad T14",
        },
        "problem_description": "The laptop does not turn on.",
    }

    payload[field] = value

    with pytest.raises(ValidationError):
        RegisterRepairRequestInput(**payload)


def test_empty_optional_fields_are_normalized_to_none() -> None:
    device = DeviceInput(
        device_type="LAPTOP",
        model="ThinkPad T14",
        brand="   ",
        serial_number="",
    )

    assert device.brand is None
    assert device.serial_number is None


def test_response_schema_creation() -> None:
    created_at = datetime.now(UTC)

    response = RegisterRepairRequestOutput(
        message="Request registered successfully.",
        tracking_code="GT-8F2K-92PX",
        status=RepairRequestStatus.REGISTERED,
        created_at=created_at,
    )

    assert response.tracking_code == "GT-8F2K-92PX"
    assert response.status == RepairRequestStatus.REGISTERED
    assert response.created_at == created_at
