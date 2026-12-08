import re
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Customer:
    full_name: str
    phone_number: str
    created_at: datetime
    customer_id: int | None = None

    def __post_init__(self) -> None:
        if not self.full_name.strip():
            raise ValueError("Customer name cannot be empty.")

        if not re.fullmatch(r"\+[1-9]\d{1,14}", self.phone_number):
            raise ValueError("Phone number must be in E.164 format.")
