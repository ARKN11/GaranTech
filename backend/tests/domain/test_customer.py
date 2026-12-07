from datetime import UTC, datetime

import pytest

from app.domain.entities.customer import Customer


def test_create_valid_customer() -> None:
    customer = Customer(
        full_name="Ali Ahmadi",
        phone_number="+989123456789",
        created_at=datetime.now(UTC),
    )

    assert customer.full_name == "Ali Ahmadi"
    assert customer.phone_number == "+989123456789"


@pytest.mark.parametrize(
    "full_name",
    ["", " ", "   "],
)
def test_reject_empty_customer_name(full_name: str) -> None:
    with pytest.raises(ValueError, match="Customer name"):
        Customer(
            full_name=full_name,
            phone_number="+989123456789",
            created_at=datetime.now(UTC),
        )


@pytest.mark.parametrize(
    "phone_number",
    [
        "09123456789",
        "989123456789",
        "+0123456789",
    ],
)
def test_reject_non_e164_phone_number(phone_number: str) -> None:
    with pytest.raises(ValueError, match="E.164"):
        Customer(
            full_name="Ali Ahmadi",
            phone_number=phone_number,
            created_at=datetime.now(UTC),
        )
