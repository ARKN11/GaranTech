import phonenumbers
from phonenumbers import NumberParseException, PhoneNumberFormat


def normalize_phone_number(phone_number: str) -> str:
    try:
        parsed_number = phonenumbers.parse(
            phone_number,
            "IR",
        )
    except NumberParseException as exc:
        raise ValueError("Invalid phone number.") from exc

    if not phonenumbers.is_valid_number(parsed_number):
        raise ValueError("Invalid phone number.")

    return phonenumbers.format_number(
        parsed_number,
        PhoneNumberFormat.E164,
    )
