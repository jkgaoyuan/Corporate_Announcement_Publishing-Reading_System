from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, verify_password
from app.crud.user import user_crud
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.core.config import settings


# A valid-format bcrypt hash used for dummy verification to prevent timing attacks.
_DUMMY_HASH = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"


class AuthService:
    async def authenticate(self, db: AsyncSession, username: str, password: str) -> Optional[User]:
        user = await user_crud.get_by_username(db, username=username)
        if not user:
            # Perform a dummy verification so that missing-user failures take
            # roughly the same time as wrong-password failures, mitigating
            # username enumeration via timing analysis.
            verify_password(password, _DUMMY_HASH)
            return None
        if not verify_password(password, user.password):
            return None
        if user.status != 1:
            return None
        return user

    async def login(self, db: AsyncSession, request: LoginRequest) -> LoginResponse:
        user = await self.authenticate(db, request.username, request.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )
        access_token = create_access_token(subject=user.username)
        return LoginResponse(
            token=access_token,
            token_type="Bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )


auth_service = AuthService()
