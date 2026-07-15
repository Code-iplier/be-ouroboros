"""Unit tests for password utilities."""

import pytest

from app.security.password_util import hash_password, verify_password


def test_hash_password():
    """Test password hashing."""
    password = "TestPassword123!"

    hashed = hash_password(password)

    assert hashed is not None
    assert hashed != password
    assert len(hashed) > 0


def test_verify_correct_password():
    """Test verification of correct password."""
    password = "TestPassword123!"

    hashed = hash_password(password)
    result = verify_password(password, hashed)

    assert result is True


def test_verify_incorrect_password():
    """Test verification of incorrect password."""
    password = "TestPassword123!"
    wrong_password = "WrongPassword123!"

    hashed = hash_password(password)
    result = verify_password(wrong_password, hashed)

    assert result is False


def test_hash_different_results():
    """Test that same password produces different hashes."""
    password = "TestPassword123!"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2
    assert verify_password(password, hash1) is True
    assert verify_password(password, hash2) is True
