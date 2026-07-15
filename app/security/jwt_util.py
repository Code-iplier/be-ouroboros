"""JWT token generation and validation (RS256)."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import jwt

from app.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class JWTUtil:
    """JWT token generation and validation using RS256."""

    def __init__(
        self,
        private_key: Optional[str] = None,
        public_key: Optional[str] = None,
        access_exp_seconds: Optional[int] = None,
        refresh_exp_seconds: Optional[int] = None,
        issuer: Optional[str] = None,
        audience: Optional[str] = None,
    ) -> None:
        self.private_key = self._normalize_key(private_key or settings.JWT_PRIVATE_KEY)
        self.public_key = self._normalize_key(public_key or settings.JWT_PUBLIC_KEY)
        self.access_exp_seconds = access_exp_seconds or settings.JWT_ACCESS_TOKEN_EXP_SECONDS
        self.refresh_exp_seconds = refresh_exp_seconds or settings.JWT_REFRESH_TOKEN_EXP_SECONDS
        self.issuer = issuer or settings.JWT_ISSUER
        self.audience = audience or settings.JWT_AUDIENCE

    @staticmethod
    def _normalize_key(raw_value: str) -> str:
        """Normalize key: handle escaped newlines."""
        if not raw_value:
            return ""
        value = raw_value.strip()
        if "\\n" in value:
            value = value.replace("\\n", "\n")
        return value

    def generate_access_token(self, user_id: str) -> str:
        """Generate an access token (short-lived)."""
        if not self.private_key:
            raise RuntimeError("JWT private key not configured")

        now = datetime.now(timezone.utc)
        payload = {
            "sub": user_id,
            "iss": self.issuer,
            "aud": self.audience,
            "iat": now,
            "exp": now + timedelta(seconds=self.access_exp_seconds),
            "jti": str(uuid.uuid4()),
            "token_type": "access",
        }

        token = jwt.encode(payload, self.private_key, algorithm="RS256")
        logger.debug("access_token_generated", user_id=user_id)
        return token

    def generate_refresh_token(self, user_id: str, session_id: Optional[str] = None) -> str:
        """Generate a refresh token (long-lived)."""
        if not self.private_key:
            raise RuntimeError("JWT private key not configured")

        now = datetime.now(timezone.utc)
        payload = {
            "sub": user_id,
            "iss": self.issuer,
            "aud": self.audience,
            "iat": now,
            "exp": now + timedelta(seconds=self.refresh_exp_seconds),
            "jti": str(uuid.uuid4()),
            "token_type": "refresh",
        }

        if session_id:
            payload["sid"] = session_id

        token = jwt.encode(payload, self.private_key, algorithm="RS256")
        logger.debug("refresh_token_generated", user_id=user_id)
        return token

    def validate_token(self, token: str) -> dict[str, Any]:
        """Validate and decode a token."""
        if not self.public_key:
            raise RuntimeError("JWT public key not configured")

        try:
            claims = jwt.decode(
                token,
                self.public_key,
                algorithms=["RS256"],
                audience=self.audience,
                issuer=self.issuer,
            )
            return claims
        except jwt.ExpiredSignatureError:
            logger.warning("token_expired")
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError as e:
            logger.warning("token_invalid", error=str(e))
            raise ValueError(f"Invalid token: {str(e)}")

    def is_access_token(self, claims: dict[str, Any]) -> bool:
        """Check if token claims represent an access token."""
        return claims.get("token_type") == "access"

    def is_refresh_token(self, claims: dict[str, Any]) -> bool:
        """Check if token claims represent a refresh token."""
        return claims.get("token_type") == "refresh"

    def get_jti_hash(self, token: str) -> str:
        """Extract and hash the JTI claim for session management."""
        import hashlib
        claims = jwt.decode(
            token,
            options={"verify_signature": False},
        )
        jti = claims.get("jti", "")
        return hashlib.sha256(jti.encode()).hexdigest()
