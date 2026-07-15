"""Pydantic models for authentication."""

import re
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PASSWORD_RE = re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#])[A-Za-z\d@$!%*?&#]{8,}$")


# ── Requests ─────────────────────────────────────────────────────


class SignupRequest(BaseModel):
    """User signup request."""

    email: EmailStr = Field(..., examples=["user@example.com"])
    password: str = Field(..., min_length=8, examples=["MyP@ssw0rd"])
    full_name: str = Field(..., min_length=1, max_length=100, examples=["John Doe"])

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        if not PASSWORD_RE.match(v):
            raise ValueError(
                "Password must be >=8 chars with uppercase, lowercase, digit, and special character (@$!%*?&#)"
            )
        return v


class LoginRequest(BaseModel):
    """User login request."""

    email: EmailStr = Field(..., examples=["user@example.com"])
    password: str = Field(..., examples=["MyP@ssw0rd"])


# ── Responses ────────────────────────────────────────────────────


class UserResponse(BaseModel):
    """User profile response."""

    id: str = Field(..., examples=["a1b2c3d4-e5f6-7890-abcd-ef1234567890"])
    email: str = Field(..., examples=["user@example.com"])
    full_name: str = Field(..., examples=["John Doe"])
    college_id: Optional[str] = Field(None, examples=["college-uuid"])
    graduation_year: Optional[int] = Field(None, examples=[2024])
    degree_type: Optional[str] = Field(None, examples=["B.Tech"])
    email_verified: bool = Field(..., examples=[True])
    is_active: bool = Field(..., examples=[True])
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """Authentication token response."""

    access_token: str = Field(..., examples=["eyJhbGciOiJSUzI1NiIs..."])
    refresh_token: str = Field(..., examples=["eyJhbGciOiJSUzI1NiIs..."])
    token_type: str = "Bearer"
    expires_in: int = Field(..., examples=[900])
    user: UserResponse


class AuthResponse(BaseModel):
    """Generic auth response."""

    message: str = Field(..., examples=["Login successful"])
    success: bool = Field(..., examples=[True])


class MessageResponse(BaseModel):
    """Generic message response."""

    message: str = Field(..., examples=["Operation successful"])
