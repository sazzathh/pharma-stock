from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions.errors import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import SessionDep
from app.modules.users.models import Role, User
from app.modules.users.repositories import UserRepository
from app.modules.users.services import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_service(session: SessionDep) -> UserService:
    return UserService(UserRepository(session))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    service: UserServiceDep,
) -> User:
    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Authentication required.")
    user_id = decode_access_token(credentials.credentials)
    return await service.get_active_user(user_id)


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def require_admin(current_user: CurrentUserDep) -> User:
    if current_user.role != Role.ADMIN:
        raise ForbiddenError("Admin role required.")
    return current_user


AdminUserDep = Annotated[User, Depends(require_admin)]
