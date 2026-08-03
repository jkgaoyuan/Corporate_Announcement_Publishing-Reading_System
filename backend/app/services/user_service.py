from app.models.user import User


class UserService:
    @staticmethod
    def get_current_user_profile(current_user: User) -> User:
        return current_user


user_service = UserService()
