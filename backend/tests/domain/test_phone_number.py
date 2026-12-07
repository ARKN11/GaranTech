import pytest

from app.domain.value_objects.phone_number import normalize_phone_number


@pytest.mark.parametrize(
    "phone_number",
    [
        "09123456789",
        "+989123456789",
        "00989123456789",
        "0912 345 6789",
        "0912-345-6789",
    ],
)
def test_normalize_valid_iranian_phone_numbers(
    phone_number: str,
) -> None:
    result = normalize_phone_number(phone_number)

    assert result == "+989123456789"


@pytest.mark.parametrize(
    "phone_number",
    [
        "",
        "123",
        "abcdefghijk",
        "0912345678",
    ],
)
def test_reject_invalid_phone_numbers(
    phone_number: str,
) -> None:
    with pytest.raises(ValueError, match="Invalid phone number"):
        normalize_phone_number(phone_number)
