from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import DeviceCategory, RepairRequestStatus


@dataclass(frozen=True)
class RegisterRepairRequestCommand:
    full_name: str
    phone_number: str
    device_category: DeviceCategory
    model: str
    problem_description: str
    brand: str | None = None
    serial_number: str | None = None


@dataclass(frozen=True)
class RegisterRepairRequestResult:
    tracking_code: str
    status: RepairRequestStatus
    created_at: datetime
