from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from app.application.ports.unit_of_work import UnitOfWork
from app.application.use_cases.register_repair_request import RegisterRepairRequest
from app.infrastructure.database.session import get_session_factory
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork


def get_unit_of_work_factory() -> Callable[[], UnitOfWork]:
    """Provide a fresh transaction scope for each application use case."""
    session_factory = get_session_factory()
    return lambda: SqlAlchemyUnitOfWork(session_factory)


def get_register_repair_request(
    unit_of_work_factory: Annotated[
        Callable[[], UnitOfWork],
        Depends(get_unit_of_work_factory),
    ],
) -> RegisterRepairRequest:
    return RegisterRepairRequest(unit_of_work_factory)
