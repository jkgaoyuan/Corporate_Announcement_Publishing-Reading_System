from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.security import oauth2_scheme, decode_access_token
from app.crud.user import user_crud
from app.models.user import User


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token_data = decode_access_token(token)
    user = await user_crud.get_by_username(db, username=token_data.sub)
    if user is None:
        raise credentials_exception
    if user.status != 1:
        raise credentials_exception
    request.state.user_id = user.id
    return user


def require_role(*role_codes: str):
    def _check_role(current_user: User = Depends(get_current_user)) -> User:
        user_roles = {role.code for role in current_user.roles}
        if not any(role in user_roles for role in role_codes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )
        return current_user
    return _check_role
