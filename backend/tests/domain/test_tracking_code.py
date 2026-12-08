import re

from app.domain.value_objects.tracking_code import (
    generate_tracking_code,
)


def test_tracking_code_has_valid_format() -> None:
    tracking_code = generate_tracking_code()

    pattern = r"GT-[A-HJ-NP-Z2-9]{4}-[A-HJ-NP-Z2-9]{4}"

    assert re.fullmatch(pattern, tracking_code)


def test_tracking_code_is_generated_as_string() -> None:
    tracking_code = generate_tracking_code()

    assert isinstance(tracking_code, str)


def test_tracking_code_has_expected_length() -> None:
    tracking_code = generate_tracking_code()

    assert len(tracking_code) == 12
