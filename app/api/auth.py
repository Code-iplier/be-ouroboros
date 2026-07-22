"""Authentication API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.auth import AuthResponse, LoginRequest, SignupRequest, TokenResponse, UserResponse
from app.models.common import ErrorResponse, MessageResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/signup",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email, password, and full name. "
    "Email must be unique. Password must be at least 8 characters with uppercase, "
    "lowercase, digit, and special character.",
    responses={
        409: {"model": ErrorResponse, "description": "Email already registered"},
    },
)
async def signup(request: SignupRequest, auth_service: AuthService = Depends(lambda: AuthService())):
    result = await auth_service.signup(
        email=request.email,
        password=request.password,
        full_name=request.full_name,
    )
    return {"message": result["message"]}


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get tokens",
    description="Authenticate with email and password. Returns a short-lived access token "
    "(15 min by default) and a long-lived refresh token (7 days by default).",
    responses={
        401: {"model": ErrorResponse, "description": "Invalid email or password"},
    },
)
async def login(request: LoginRequest, auth_service: AuthService = Depends(lambda: AuthService())):
    result = await auth_service.login(email=request.email, password=request.password)
    return {
        "access_token": result["access_token"],
        "refresh_token": result["refresh_token"],
        "token_type": "Bearer",
        "expires_in": result["expires_in"],
        "user": UserResponse(
            id=result["user_id"],
            email=result["email"],
            full_name=result["full_name"],
            email_verified=False,
            is_active=True,
            created_at=None,
            updated_at=None,
        ),
    }


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Exchange a valid refresh token for a new access token. "
    "The refresh token is not rotated — use the same refresh token until it expires.",
    responses={
        401: {"model": ErrorResponse, "description": "Invalid or expired refresh token"},
    },
)
async def refresh_token(
    refresh_token: str,
    auth_service: AuthService = Depends(lambda: AuthService()),
):
    result = await auth_service.refresh_token(refresh_token)
    return result


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Returns the profile of the currently authenticated user. " "Requires a valid Bearer access token.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated or token expired"},
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
async def get_current_user_profile(
    user_id: str = Depends(get_current_user_id),
    auth_service: AuthService = Depends(lambda: AuthService()),
):
    user = await auth_service.get_current_user(user_id)
    return UserResponse(**user)
