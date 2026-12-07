class ApplicationError(Exception):
    """Base class for application-level errors."""


class ResourceNotFoundError(ApplicationError):
    """Raised when a requested resource does not exist."""


class ResourceConflictError(ApplicationError):
    """Raised when an operation conflicts with existing data."""


class InvalidPhoneNumberError(ApplicationError):
    """Raised when a phone number is invalid."""


class DeviceConflictError(ResourceConflictError):
    """Raised when an existing device has conflicting information."""


class TrackingCodeConflictError(ResourceConflictError):
    """Raised when a generated tracking code already exists in storage."""


class TrackingCodeGenerationError(ApplicationError):
    """Raised when a unique tracking code cannot be generated."""
