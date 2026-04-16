from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RegisterRequest(BaseModel):
    phone: str = Field(min_length=11, max_length=20)
    password: str = Field(min_length=1, max_length=128)
    username: str = Field(min_length=1, max_length=50)
    gender: Literal[0, 1, 2]

    @field_validator("phone", mode="before")
    @classmethod
    def strip_phone(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        return v.strip()

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        s = v.strip()
        if not s:
            raise ValueError("用户名不能为空")
        return s


class LoginRequest(BaseModel):
    phone: str = Field(min_length=11, max_length=20)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("phone", mode="before")
    @classmethod
    def strip_phone(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        return v.strip()


class AuthUserInfo(BaseModel):
    user_id: int
    phone: str
    username: str
    gender: int
    role: int

    model_config = ConfigDict(from_attributes=True)


class RegisterResponseData(BaseModel):
    user_id: int
    role: int


class LoginResponseData(BaseModel):
    token: str
    user_info: AuthUserInfo
