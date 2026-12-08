"""Database models and connection utilities for GaranTech."""
from app.infrastructure.database.base import Base
from app.infrastructure.database.models import Customer, Device, RepairRequest

__all__ = ["Base", "Customer", "Device", "RepairRequest"]
