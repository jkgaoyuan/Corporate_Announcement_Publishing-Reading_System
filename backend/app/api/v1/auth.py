from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import create_access_token, decode_access_token, oauth2_scheme
from app.schemas.auth import LoginRequest, LoginResponse
from app.schemas.common import ApiResponse
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    response = await auth_service.login(db, request)
    return ApiResponse.success(response)


@router.post("/refresh", response_model=ApiResponse[LoginResponse])
async def refresh(token: str = Depends(oauth2_scheme)):
    token_data = decode_access_token(token)
    new_token = create_access_token(subject=token_data.sub)
    return ApiResponse.success(
        LoginResponse(
            token=new_token,
            token_type="Bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
    )


@router.post("/logout", response_model=ApiResponse[None])
async def logout():
    # Token discard is handled client-side; server-side blocklist can be added later.
    return ApiResponse.success()
