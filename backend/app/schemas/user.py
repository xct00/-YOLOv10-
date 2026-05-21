from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class UserInfoResponse(BaseModel):
    id: int
    username: str
    nickname: str
    avatar: str
    email: str
    phone: str
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateUserRequest(BaseModel):
    nickname: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
