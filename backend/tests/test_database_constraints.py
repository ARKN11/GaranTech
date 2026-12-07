from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.infrastructure.database.models import Customer, Device, RepairRequest


def add_customer(session, phone="+989123456789"):
    obj = Customer(full_name="Ali Ahmadi", phone_number=phone)
    session.add(obj)
    session.flush()
    return obj


def add_device(session, customer, serial=None, category="LAPTOP"):
    obj = Device(customer_id=customer.customer_id, category=category, brand="Lenovo", model="T14", serial_number=serial)
    session.add(obj)
    session.flush()
    return obj


def add_request(session, customer, device, code="GT-TEST-001", status="REGISTERED"):
    obj = RepairRequest(
        customer_id=customer.customer_id, device_id=device.device_id,
        tracking_code=code, initial_description="Device does not turn on.",
        current_status=status, submitted_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    session.add(obj)
    session.flush()
    return obj


def test_valid_customer_device_and_request(session):
    customer = add_customer(session)
    device = add_device(session, customer)
    request = add_request(session, customer, device)
    assert request.current_status == "REGISTERED"


def test_customer_phone_must_be_unique(session):
    add_customer(session)
    session.add(Customer(full_name="Another", phone_number="+989123456789"))
    with pytest.raises(IntegrityError):
        session.flush()


def test_tracking_code_must_be_unique(session):
    customer = add_customer(session)
    device = add_device(session, customer)
    add_request(session, customer, device, "GT-DUPLICATE")
    session.add(RepairRequest(
        customer_id=customer.customer_id, device_id=device.device_id,
        tracking_code="GT-DUPLICATE", initial_description="Another issue",
        submitted_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc),
    ))
    with pytest.raises(IntegrityError):
        session.flush()


def test_same_customer_non_null_serial_must_be_unique(session):
    customer = add_customer(session)
    add_device(session, customer, serial="SN-001")
    session.add(Device(customer_id=customer.customer_id, category="MOBILE", model="Phone", serial_number="SN-001"))
    with pytest.raises(IntegrityError):
        session.flush()


def test_multiple_null_serials_are_allowed(session):
    customer = add_customer(session)
    add_device(session, customer, serial=None)
    add_device(session, customer, serial=None, category="MOBILE")


def test_same_serial_can_exist_for_different_customers(session):
    c1 = add_customer(session, "+989111111111")
    c2 = add_customer(session, "+989122222222")
    add_device(session, c1, serial="SHARED-SERIAL")
    add_device(session, c2, serial="SHARED-SERIAL")


@pytest.mark.parametrize("category", ["TABLET", "", "mobile"])
def test_invalid_device_category_is_rejected(session, category):
    customer = add_customer(session)
    session.add(Device(customer_id=customer.customer_id, category=category, model="X"))
    with pytest.raises(IntegrityError):
        session.flush()


def test_invalid_request_status_is_rejected(session):
    customer = add_customer(session)
    device = add_device(session, customer)
    session.add(RepairRequest(
        customer_id=customer.customer_id, device_id=device.device_id,
        tracking_code="GT-BAD-STATUS", initial_description="Problem",
        current_status="APPROVED", submitted_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    ))
    with pytest.raises(IntegrityError):
        session.flush()


def test_device_must_belong_to_same_customer_as_request(session):
    customer_a = add_customer(session, "+989111111111")
    customer_b = add_customer(session, "+989122222222")
    device_a = add_device(session, customer_a)
    session.add(RepairRequest(
        customer_id=customer_b.customer_id, device_id=device_a.device_id,
        tracking_code="GT-WRONG-OWNER", initial_description="Problem",
        submitted_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc),
    ))
    with pytest.raises(IntegrityError):
        session.flush()


def test_foreign_keys_are_enabled(session):
    assert session.connection().exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1


def test_cancelled_status_requires_cancelled_at(session):
    customer = add_customer(session)
    device = add_device(session, customer)
    session.add(RepairRequest(
        customer_id=customer.customer_id, device_id=device.device_id,
        tracking_code="GT-CANCEL-NO-DATE", initial_description="Problem",
        current_status="CANCELLED", submitted_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    ))
    with pytest.raises(IntegrityError):
        session.flush()
