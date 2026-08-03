from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.user import UserOut

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserOut])
async def get_current_user(current_user: User = Depends(get_current_user)):
    return ApiResponse.success(UserOut.model_validate(current_user))
