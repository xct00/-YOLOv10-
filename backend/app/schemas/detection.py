from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_name: str = ""


class DetectResponse(BaseModel):
    id: int
    detect_type: str = "photo"
    image_url: str
    result_image_url: str
    count: int
    confidence_avg: float
    created_at: datetime
    boxes: List[BoundingBox]

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    items: List[DetectResponse]
    total: int
