from datetime import UTC, datetime

import pytest

from app.domain.entities.device import Device
from app.domain.enums import DeviceCategory


def test_create_valid_device() -> None:
    device = Device(
        customer_id=1,
        category=DeviceCategory.LAPTOP,
        model="ThinkPad T14",
        brand="Lenovo",
        serial_number="ABC123456",
        created_at=datetime.now(UTC),
    )

    assert device.customer_id == 1
    assert device.category == DeviceCategory.LAPTOP
    assert device.model == "ThinkPad T14"


@pytest.mark.parametrize("customer_id", [0, -1])
def test_reject_invalid_customer_id(customer_id: int) -> None:
    with pytest.raises(ValueError, match="Customer ID"):
        Device(
            customer_id=customer_id,
            category=DeviceCategory.LAPTOP,
            model="ThinkPad T14",
            created_at=datetime.now(UTC),
        )


@pytest.mark.parametrize("model", ["", " ", "   "])
def test_reject_empty_model(model: str) -> None:
    with pytest.raises(ValueError, match="model"):
        Device(
            customer_id=1,
            category=DeviceCategory.LAPTOP,
            model=model,
            created_at=datetime.now(UTC),
        )


def test_reject_empty_brand() -> None:
    with pytest.raises(ValueError, match="brand"):
        Device(
            customer_id=1,
            category=DeviceCategory.LAPTOP,
            model="ThinkPad T14",
            brand=" ",
            created_at=datetime.now(UTC),
        )


def test_reject_empty_serial_number() -> None:
    with pytest.raises(ValueError, match="serial number"):
        Device(
            customer_id=1,
            category=DeviceCategory.LAPTOP,
            model="ThinkPad T14",
            serial_number=" ",
            created_at=datetime.now(UTC),
        )


def test_reject_invalid_category() -> None:
    with pytest.raises(TypeError, match="category"):
        Device(
            customer_id=1,
            category="TABLET",  # type: ignore[arg-type]
            model="iPad",
            created_at=datetime.now(UTC),
        )
