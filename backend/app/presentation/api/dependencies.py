from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.application.ports.unit_of_work import UnitOfWork
from app.application.use_cases.register_repair_request import RegisterRepairRequest


def get_unit_of_work_factory() -> Callable[[], UnitOfWork]:
    """Provide the persistence boundary once the database adapter is configured."""
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Repair request registration is temporarily unavailable.",
    )


def get_register_repair_request(
    unit_of_work_factory: Annotated[
        Callable[[], UnitOfWork],
        Depends(get_unit_of_work_factory),
    ],
) -> RegisterRepairRequest:
    return RegisterRepairRequest(unit_of_work_factory)
