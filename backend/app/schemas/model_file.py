from pydantic import BaseModel
from datetime import datetime


class ModelFileResponse(BaseModel):
    id: int
    name: str
    filename: str
    file_size: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
