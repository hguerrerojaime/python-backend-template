from datetime import datetime, timezone


def parse_bool(value: str) -> bool:
    """Parse a string value into a boolean."""
    if isinstance(value, bool):
        return value
    if value.lower() in {"true", "1", "yes", "y"}:
        return True
    elif value.lower() in {"false", "0", "no", "n"}:
        return False
    else:
        raise ValueError(f"Cannot parse '{value}' as a boolean.")


def now() -> datetime:
    """Returns the current UTC time."""
    return datetime.now(timezone.utc)


def parse_list(value: str) -> list:
    """Parse a comma-separated string into a list of strings."""
    if isinstance(value, list):
        return value
    return [item.strip() for item in value.split(",") if item.strip()]
