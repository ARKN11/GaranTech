from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.application.errors import (
    InvalidPhoneNumberError,
    ResourceConflictError,
    ResourceNotFoundError,
)
from app.presentation.api.exception_handlers import (
    application_error_handler,
    unexpected_error_handler,
)

exception_test_app = FastAPI(debug=False)

exception_test_app.add_exception_handler(
    Exception,
    unexpected_error_handler,
)

exception_test_app.add_exception_handler(
    InvalidPhoneNumberError,
    application_error_handler,
)

exception_test_app.add_exception_handler(
    ResourceConflictError,
    application_error_handler,
)

exception_test_app.add_exception_handler(
    ResourceNotFoundError,
    application_error_handler,
)


@exception_test_app.get("/test-invalid-phone")
def invalid_phone_endpoint() -> None:
    raise InvalidPhoneNumberError()


@exception_test_app.get("/test-conflict")
def conflict_endpoint() -> None:
    raise ResourceConflictError()


@exception_test_app.get("/test-not-found")
def not_found_endpoint() -> None:
    raise ResourceNotFoundError()


@exception_test_app.get("/test-internal-error")
def internal_error_endpoint() -> None:
    raise RuntimeError("Sensitive internal information")


client = TestClient(
    exception_test_app,
    raise_server_exceptions=False,
)


def test_invalid_phone_number_returns_422() -> None:
    response = client.get("/test-invalid-phone")

    assert response.status_code == 422
    assert response.json() == {"detail": "Invalid phone number."}


def test_application_conflict_returns_409() -> None:
    response = client.get("/test-conflict")

    assert response.status_code == 409
    assert response.json() == {"detail": "Resource conflict."}


def test_application_not_found_returns_404() -> None:
    response = client.get("/test-not-found")

    assert response.status_code == 404
    assert response.json() == {"detail": "Resource not found."}


def test_unexpected_error_returns_generic_500() -> None:
    response = client.get("/test-internal-error")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error."}
    assert "Sensitive internal information" not in response.text
