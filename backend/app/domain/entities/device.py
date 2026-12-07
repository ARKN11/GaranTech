from dataclasses import dataclass
from datetime import datetime

from app.domain.enums import DeviceCategory


@dataclass
class Device:
    customer_id: int
    category: DeviceCategory
    model: str
    created_at: datetime
    brand: str | None = None
    serial_number: str | None = None
    device_id: int | None = None

    def __post_init__(self) -> None:
        if self.customer_id <= 0:
            raise ValueError("Customer ID must be positive.")

        if not self.model.strip():
            raise ValueError("Device model cannot be empty.")

        if self.brand is not None and not self.brand.strip():
            raise ValueError("Device brand cannot be empty.")

        if self.serial_number is not None and not self.serial_number.strip():
            raise ValueError("Device serial number cannot be empty.")

        if not isinstance(self.category, DeviceCategory):
            raise TypeError("Device category must be a DeviceCategory")
