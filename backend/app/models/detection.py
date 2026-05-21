from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.db.database import Base


class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    detect_type = Column(String(10), default="photo", comment="检测类型: photo/video")
    image_url = Column(String(500), nullable=False, comment="原始文件路径")
    result_image_url = Column(String(500), nullable=False, comment="结果文件路径")
    count = Column(Integer, default=0, comment="检测到的穗头数量")
    confidence_avg = Column(Float, default=0.0, comment="平均置信度")
    boxes = Column(JSON, default=list, comment="检测框数据")
    created_at = Column(DateTime, server_default=func.now())
