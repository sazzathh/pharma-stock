from app.core.exceptions.errors import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.users.models import Role, User
from app.modules.users.repositories import UserRepository
from app.modules.users.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)


class UserService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    async def register(self, payload: RegisterRequest) -> TokenResponse:
        existing = await self.repo.get_by_email(payload.email)
        if existing:
            raise ConflictError("User", payload.email)

        user = await self.repo.create(
            email=payload.email,
            full_name=payload.full_name,
            password_hash=hash_password(payload.password),
            role=Role.STAFF,
        )
        return TokenResponse(
            access_token=create_access_token(user.id),
            user=UserOut.model_validate(user),
        )

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedError("Account is inactive.")

        return TokenResponse(
            access_token=create_access_token(user.id),
            user=UserOut.model_validate(user),
        )

    async def get_active_user(self, user_id: int) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or inactive.")
        return user
