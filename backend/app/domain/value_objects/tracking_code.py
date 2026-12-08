import secrets

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_tracking_code() -> str:
    random_part = "".join(secrets.choice(ALPHABET) for _ in range(8))

    return f"GT-{random_part[:4]}-{random_part[4:]}"
