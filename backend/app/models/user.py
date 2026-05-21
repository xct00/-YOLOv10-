from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False, comment="账户名")
    nickname = Column(String(50), nullable=False, comment="昵称")
    hashed_password = Column(String(255), nullable=False)
    avatar = Column(String(500), default="", comment="头像URL")
    email = Column(String(100), default="", comment="邮箱")
    phone = Column(String(20), default="", comment="手机号")
    created_at = Column(DateTime, server_default=func.now())
