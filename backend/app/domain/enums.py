from enum import StrEnum


class DeviceCategory(StrEnum):
    MOBILE = "MOBILE"
    LAPTOP = "LAPTOP"


class RepairRequestStatus(StrEnum):
    REGISTERED = "REGISTERED"
