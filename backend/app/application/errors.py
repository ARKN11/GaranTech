class ApplicationError(Exception):
    """Base class for application-level errors."""


class ResourceNotFoundError(ApplicationError):
    """Raised when a requested resource does not exist."""


class ResourceConflictError(ApplicationError):
    """Raised when an operation conflicts with existing data."""