"""Helper functions and utilities."""

import re
import uuid
from typing import Any, Optional


def generate_uuid() -> str:
    """Generate a UUID v4 string."""
    return str(uuid.uuid4())


def is_valid_email(email: str) -> bool:
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def is_valid_uuid(value: str) -> bool:
    """Validate UUID format."""
    try:
        uuid.UUID(value)
        return True
    except ValueError:
        return False


def truncate_string(value: str, length: int = 100) -> str:
    """Truncate string to specified length."""
    if len(value) <= length:
        return value
    return value[: length - 3] + "..."


def to_dict(obj: Any) -> dict[str, Any]:
    """Convert object to dictionary (handle datetime, UUID, etc)."""
    from datetime import datetime

    if isinstance(obj, dict):
        return obj
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, uuid.UUID):
        return str(obj)
    if hasattr(obj, "__dict__"):
        return obj.__dict__
    return str(obj)


def paginate(
    total: int,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    """Calculate pagination metadata."""
    total_pages = (total + limit - 1) // limit  # Ceiling division
    current_page = (offset // limit) + 1

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "page": current_page,
        "total_pages": total_pages,
        "has_next": (offset + limit) < total,
        "has_prev": offset > 0,
    }


def mask_email(email: str) -> str:
    """Mask email for display (e.g., u***@example.com)."""
    local, domain = email.split("@")
    if len(local) <= 1:
        masked_local = "*"
    else:
        masked_local = local[0] + "*" * (len(local) - 1)
    return f"{masked_local}@{domain}"
