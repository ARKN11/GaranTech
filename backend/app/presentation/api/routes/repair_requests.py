from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.application.dto.repair_request import RegisterRepairRequestCommand
from app.application.use_cases.register_repair_request import RegisterRepairRequest
from app.presentation.api.dependencies import get_register_repair_request
from app.presentation.schemas.repair_request import (
    RegisterRepairRequestInput,
    RegisterRepairRequestOutput,
)

router = APIRouter(tags=["Repair Requests"])


@router.post(
    "/requests",
    response_model=RegisterRepairRequestOutput,
    status_code=status.HTTP_201_CREATED,
)
def register_repair_request(
    payload: RegisterRepairRequestInput,
    use_case: Annotated[
        RegisterRepairRequest,
        Depends(get_register_repair_request),
    ],
) -> RegisterRepairRequestOutput:
    command = RegisterRepairRequestCommand(
        full_name=payload.full_name,
        phone_number=payload.phone_number,
        device_category=payload.device.device_type,
        brand=payload.device.brand,
        model=payload.device.model,
        serial_number=payload.device.serial_number,
        problem_description=payload.problem_description,
    )
    result = use_case.execute(command)

    return RegisterRepairRequestOutput(
        message="Request registered successfully.",
        tracking_code=result.tracking_code,
        status=result.status,
        created_at=result.created_at,
    )
