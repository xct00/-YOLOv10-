from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class ModelFile(Base):
    __tablename__ = "model_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False, comment="模型名称")
    filename = Column(String(255), nullable=False, comment="文件名")
    file_size = Column(Float, default=0.0, comment="文件大小(MB)")
    is_active = Column(Boolean, default=False, comment="是否为当前使用模型")
    created_at = Column(DateTime, server_default=func.now())
