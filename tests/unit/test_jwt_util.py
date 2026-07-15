"""Unit tests for JWT utilities."""

import pytest

from app.security.jwt_util import JWTUtil
from app.utils.helpers import is_valid_uuid


def test_generate_access_token():
    """Test access token generation."""
    jwt = JWTUtil()
    user_id = "test-user-id"

    token = jwt.generate_access_token(user_id)

    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_validate_access_token():
    """Test access token validation."""
    jwt = JWTUtil()
    user_id = "test-user-id"

    token = jwt.generate_access_token(user_id)
    claims = jwt.validate_token(token)

    assert claims is not None
    assert claims["sub"] == user_id
    assert claims["typ"] == "access"


def test_generate_refresh_token():
    """Test refresh token generation."""
    jwt = JWTUtil()
    user_id = "test-user-id"
    session_id = "test-session-id"

    token = jwt.generate_refresh_token(user_id, session_id)

    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_validate_refresh_token():
    """Test refresh token validation."""
    jwt = JWTUtil()
    user_id = "test-user-id"
    session_id = "test-session-id"

    token = jwt.generate_refresh_token(user_id, session_id)
    claims = jwt.validate_token(token)

    assert claims is not None
    assert claims["sub"] == user_id
    assert claims["typ"] == "refresh"


def test_is_access_token():
    """Test access token type check."""
    jwt = JWTUtil()
    user_id = "test-user-id"

    token = jwt.generate_access_token(user_id)
    claims = jwt.validate_token(token)

    assert jwt.is_access_token(claims) is True
    assert jwt.is_refresh_token(claims) is False


def test_is_refresh_token():
    """Test refresh token type check."""
    jwt = JWTUtil()
    user_id = "test-user-id"

    token = jwt.generate_refresh_token(user_id)
    claims = jwt.validate_token(token)

    assert jwt.is_refresh_token(claims) is True
    assert jwt.is_access_token(claims) is False


def test_invalid_token():
    """Test validation of invalid token."""
    jwt = JWTUtil()

    with pytest.raises(ValueError):
        jwt.validate_token("invalid.token.here")
