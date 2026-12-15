from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domain.enums import DeviceCategory, RepairRequestStatus


class DeviceInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    device_type: DeviceCategory
    brand: str | None = Field(default=None, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    serial_number: str | None = Field(default=None, max_length=100)

    @field_validator("brand", "serial_number", mode="before")
    @classmethod
    def normalize_optional_fields(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None

        return value


class RegisterRepairRequestInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=1, max_length=150)
    phone_number: str = Field(min_length=1, max_length=30)
    device: DeviceInput
    problem_description: str = Field(min_length=1, max_length=2000)


class RegisterRepairRequestOutput(BaseModel):
    message: str
    tracking_code: str
    status: RepairRequestStatus
    created_at: datetime
