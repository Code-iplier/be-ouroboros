"""Authentication service."""

from typing import Any, Dict, Optional

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.user_repo import UserRepository
from app.security.jwt_util import JWTUtil
from app.security.password_util import hash_password, verify_password
from app.utils.exceptions import AuthenticationError, DuplicateError

logger = get_logger(__name__)


class AuthService:
    """Authentication business logic."""

    def __init__(
        self,
        user_repo: Optional[UserRepository] = None,
        jwt_util: Optional[JWTUtil] = None,
    ) -> None:
        self._user_repo = user_repo
        self.jwt_util = jwt_util or JWTUtil()

    @property
    def user_repo(self) -> UserRepository:
        if self._user_repo is None:
            self._user_repo = UserRepository(get_pool())
        return self._user_repo

    async def signup(
        self,
        email: str,
        password: str,
        full_name: str,
    ) -> Dict[str, Any]:
        """Register a new user."""
        # Check if email already exists
        if await self.user_repo.email_exists(email):
            raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

        # Create user
        try:
            user = await self.user_repo.create(
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
            )
        except DuplicateError as e:
            raise HTTPException(status.HTTP_409_CONFLICT, str(e))

        logger.info("user_signup_successful", user_id=user["id"], email=email)
        return {
            "user_id": user["id"],
            "email": email,
            "message": "Signup successful. You can now login.",
        }

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user and return tokens."""
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user["password_hash"]):
            logger.warning("login_failed", email=email)
            raise AuthenticationError("Invalid email or password")

        if not user["is_active"]:
            raise AuthenticationError("Account is inactive")

        # Generate tokens
        access_token = self.jwt_util.generate_access_token(user["id"])
        refresh_token = self.jwt_util.generate_refresh_token(user["id"])

        logger.info("login_successful", user_id=user["id"], email=email)

        return {
            "user_id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "expires_in": self.jwt_util.access_exp_seconds,
        }

    async def refresh_token(self, refresh_token: str) -> Dict[str, Any]:
        """Generate new access token using refresh token."""
        try:
            claims = self.jwt_util.validate_token(refresh_token)
            if not self.jwt_util.is_refresh_token(claims):
                raise ValueError("Not a refresh token")
        except ValueError as e:
            raise AuthenticationError(str(e))

        user_id = claims.get("sub")
        new_access_token = self.jwt_util.generate_access_token(user_id)

        logger.info("token_refreshed", user_id=user_id)

        return {
            "access_token": new_access_token,
            "token_type": "Bearer",
            "expires_in": self.jwt_util.access_exp_seconds,
        }

    async def get_current_user(self, user_id: str) -> Dict[str, Any]:
        """Get current user profile."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

        return {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "college_id": user["college_id"],
            "graduation_year": user["graduation_year"],
            "degree_type": user["degree_type"],
            "email_verified": user["email_verified"],
            "is_active": user["is_active"],
            "created_at": user["created_at"],
            "updated_at": user["updated_at"],
        }
