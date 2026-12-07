import re
from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import RepairRequestStatus


@dataclass
class RepairRequest:
    customer_id: int
    device_id: int
    tracking_code: str
    problem_description: str
    current_status: RepairRequestStatus
    submitted_at: datetime
    request_id: int | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if self.customer_id <= 0:
            raise ValueError("Customer ID must be positive.")

        if self.device_id <= 0:
            raise ValueError("Device ID must be positive.")

        if not re.fullmatch(
            r"GT-[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{4}-[ABCDEFGHJKLMNPQRSTUVWXYZ23456789]{4}",
            self.tracking_code,
        ):
            raise ValueError("Invalid tracking code format.")

        if not self.problem_description.strip():
            raise ValueError("Problem description cannot be empty.")

        if not isinstance(self.current_status, RepairRequestStatus):
            raise TypeError("Current status must be a RepairRequestStatus.")
        if self.updated_at is not None and self.updated_at < self.submitted_at:
            raise ValueError("Updated time cannot precede submitted time.")
