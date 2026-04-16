from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_database
from crud.auth import create_registered_user, get_user_by_phone
from dependencies.auth import get_current_user
from models.users import User
from schemas.auth import (
    AuthUserInfo,
    LoginRequest,
    LoginResponseData,
    RegisterRequest,
    RegisterResponseData,
)
from schemas.response import ApiResponse
from services.auth_jwt import create_access_token
from services.password_hash import verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _user_to_info(user: User) -> AuthUserInfo:
    return AuthUserInfo(
        user_id=user.id,
        phone=user.phone,
        username=user.username,
        gender=user.gender,
        role=user.role,
    )


@router.post("/register", response_model=ApiResponse)
async def register(
    body: RegisterRequest,
    db: AsyncSession = Depends(get_database),
):
    try:
        user = await create_registered_user(
            db,
            phone=body.phone,
            password=body.password,
            username=body.username,
            gender=body.gender,
        )
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="手机号已注册",
        ) from None

    data = RegisterResponseData(user_id=user.id, role=user.role)
    return ApiResponse(code=200, message="注册成功", data=data)


@router.post("/login", response_model=ApiResponse)
async def login(
    body: LoginRequest,
    db: AsyncSession = Depends(get_database),
):
    user = await get_user_by_phone(db, body.phone)
    if user is None or not verify_password(body.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误",
        )
    if user.status == 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号被禁用",
        )

    token = create_access_token(user_id=user.id)
    data = LoginResponseData(token=token, user_info=_user_to_info(user))
    return ApiResponse(code=200, message="登录成功", data=data)


@router.get("/me", response_model=ApiResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    data = _user_to_info(current_user)
    return ApiResponse(code=200, message="success", data=data)


@router.post("/logout", response_model=ApiResponse)
async def logout(_current_user: User = Depends(get_current_user)):
    return ApiResponse(code=200, message="退出成功", data=None)
