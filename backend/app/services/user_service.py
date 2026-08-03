from fastapi import Depends

from app.api.deps import get_current_user
from app.models.user import User


class UserService:
    @staticmethod
    def get_current_user_profile(current_user: User = Depends(get_current_user)) -> User:
        return current_user


user_service = UserService()
