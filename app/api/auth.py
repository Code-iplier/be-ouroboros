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
    responses={409: {"model": ErrorResponse}},
)
async def signup(request: SignupRequest, auth_service: AuthService = Depends(lambda: AuthService())):
    """Register a new user."""
    result = await auth_service.signup(
        email=request.email,
        password=request.password,
        full_name=request.full_name,
    )
    return {"message": result["message"]}


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}},
)
async def login(request: LoginRequest, auth_service: AuthService = Depends(lambda: AuthService())):
    """Login and get access token."""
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


@router.post("/refresh")
async def refresh_token(
    refresh_token: str,
    auth_service: AuthService = Depends(lambda: AuthService()),
):
    """Refresh access token."""
    result = await auth_service.refresh_token(refresh_token)
    return result


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    user_id: str = Depends(get_current_user_id),
    auth_service: AuthService = Depends(lambda: AuthService()),
):
    """Get current user profile."""
    user = await auth_service.get_current_user(user_id)
    return UserResponse(**user)
