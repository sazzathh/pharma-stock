from fastapi import APIRouter, status

from app.modules.users.dependencies import CurrentUserDep, UserServiceDep
from app.modules.users.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest, service: UserServiceDep
) -> TokenResponse:
    return await service.register(payload)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, service: UserServiceDep) -> TokenResponse:
    return await service.login(payload)


@router.get("/me", response_model=UserOut)
async def me(current_user: CurrentUserDep) -> UserOut:
    return UserOut.model_validate(current_user)
