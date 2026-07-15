"""Unit tests for helper utilities."""

import uuid

import pytest

from app.utils.helpers import (
    generate_uuid,
    is_valid_email,
    is_valid_uuid,
    mask_email,
    truncate_string,
)


def test_generate_uuid():
    """Test UUID generation."""
    uid = generate_uuid()

    assert uid is not None
    assert isinstance(uid, str)
    assert len(uid) == 36  # UUID4 format: 8-4-4-4-12


def test_is_valid_email_valid():
    """Test valid email validation."""
    valid_emails = [
        "user@example.com",
        "test.email@domain.co.uk",
        "user+tag@example.com",
    ]

    for email in valid_emails:
        assert is_valid_email(email) is True


def test_is_valid_email_invalid():
    """Test invalid email validation."""
    invalid_emails = [
        "not-an-email",
        "user@",
        "@example.com",
        "user @example.com",
    ]

    for email in invalid_emails:
        assert is_valid_email(email) is False


def test_is_valid_uuid_valid():
    """Test valid UUID validation."""
    valid_uuid = str(uuid.uuid4())
    assert is_valid_uuid(valid_uuid) is True


def test_is_valid_uuid_invalid():
    """Test invalid UUID validation."""
    invalid_uuids = [
        "not-a-uuid",
        "12345678-1234-1234-1234",
        "",
        "00000000-0000-0000-0000-000000000000",  # This is actually valid
    ]

    assert is_valid_uuid(invalid_uuids[0]) is False
    assert is_valid_uuid(invalid_uuids[1]) is False
    assert is_valid_uuid(invalid_uuids[2]) is False


def test_truncate_string():
    """Test string truncation."""
    long_string = "This is a very long string that needs to be truncated"

    truncated = truncate_string(long_string, 20)

    assert len(truncated) == 23  # 20 + "..."
    assert truncated.endswith("...")


def test_truncate_string_short():
    """Test truncation of short string."""
    short_string = "Short"

    truncated = truncate_string(short_string, 20)

    assert truncated == short_string


def test_mask_email():
    """Test email masking."""
    email = "myemail@example.com"

    masked = mask_email(email)

    assert masked is not None
    assert "@example.com" in masked
    assert "m" in masked
    assert "*" in masked
