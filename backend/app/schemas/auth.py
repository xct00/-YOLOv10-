from pydantic import BaseModel, field_validator
import re


class RegisterRequest(BaseModel):
    username: str
    nickname: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not 3 <= len(v) <= 20:
            raise ValueError("账户名长度为 3-20 个字符")
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("账户名只能包含字母、数字和下划线")
        return v

    @field_validator("nickname")
    @classmethod
    def validate_nickname(cls, v: str) -> str:
        if not 2 <= len(v) <= 20:
            raise ValueError("昵称长度为 2-20 个字符")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("密码至少 6 位")
        return v


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    nickname: str
