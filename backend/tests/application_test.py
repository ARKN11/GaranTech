from datetime import UTC, datetime

import pytest

from app.application.dto.repair_request import (
    RegisterRepairRequestCommand,
    RegisterRepairRequestResult,
)
from app.domain.enums import DeviceCategory, RepairRequestStatus


def test_register_repair_request_command_creation() -> None:
    command = RegisterRepairRequestCommand(
        full_name="Ali Ahmadi",
        phone_number="09123456789",
        device_category=DeviceCategory.LAPTOP,
        model="ThinkPad T14",
        problem_description="The laptop does not turn on.",
    )

    assert command.full_name == "Ali Ahmadi"
    assert command.brand is None
    assert command.serial_number is None


def test_command_is_immutable() -> None:
    command = RegisterRepairRequestCommand(
        full_name="Ali Ahmadi",
        phone_number="09123456789",
        device_category=DeviceCategory.LAPTOP,
        model="ThinkPad T14",
        problem_description="The laptop does not turn on.",
    )

    with pytest.raises(AttributeError):
        command.full_name = "Another Name"  # type: ignore[misc]


def test_register_repair_request_result_creation() -> None:
    created_at = datetime.now(UTC)

    result = RegisterRepairRequestResult(
        tracking_code="GT-8F2K-92PX",
        status=RepairRequestStatus.REGISTERED,
        created_at=created_at,
    )

    assert result.tracking_code == "GT-8F2K-92PX"
    assert result.status == RepairRequestStatus.REGISTERED
    assert result.created_at == created_at


from app.application.errors import (
    ApplicationError,
    DeviceConflictError,
    InvalidPhoneNumberError,
    ResourceConflictError,
    TrackingCodeGenerationError,
)


def test_device_conflict_is_a_resource_conflict() -> None:
    error = DeviceConflictError()

    assert isinstance(error, ResourceConflictError)
    assert isinstance(error, ApplicationError)


def test_invalid_phone_number_is_application_error() -> None:
    error = InvalidPhoneNumberError()

    assert isinstance(error, ApplicationError)


def test_tracking_code_generation_error_is_application_error() -> None:
    error = TrackingCodeGenerationError()

    assert isinstance(error, ApplicationError)
