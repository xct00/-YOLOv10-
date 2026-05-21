import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.models.user import User
from app.models.model_file import ModelFile
from app.schemas.model_file import ModelFileResponse
from app.core.security import get_current_user
from app.core.config import settings

router = APIRouter(prefix="/models", tags=["模型管理"])

MODEL_DIR = "weights"


@router.get("", response_model=List[ModelFileResponse])
def list_models(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(ModelFile).filter(ModelFile.user_id == current_user.id).order_by(ModelFile.created_at.desc()).all()


@router.post("", response_model=ModelFileResponse)
async def upload_model(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in (".pt", ".pth", ".onnx"):
        raise HTTPException(status_code=400, detail="仅支持 .pt / .pth / .onnx 格式")

    os.makedirs(MODEL_DIR, exist_ok=True)
    filename = file.filename or f"model{ext}"
    save_path = os.path.join(MODEL_DIR, filename)

    # 如果同名文件已存在，加 uuid 前缀
    if os.path.exists(save_path):
        import uuid
        filename = f"{uuid.uuid4().hex[:8]}_{filename}"
        save_path = os.path.join(MODEL_DIR, filename)

    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    file_size = round(os.path.getsize(save_path) / 1024 / 1024, 2)
    name = os.path.splitext(file.filename or filename)[0]

    record = ModelFile(
        user_id=current_user.id,
        name=name,
        filename=filename,
        file_size=file_size,
        is_active=False,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.put("/{model_id}/activate")
def activate_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """将指定模型设为当前使用模型"""
    model = db.query(ModelFile).filter(
        ModelFile.id == model_id, ModelFile.user_id == current_user.id
    ).first()
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")

    # 取消其他激活
    db.query(ModelFile).filter(ModelFile.user_id == current_user.id).update({"is_active": False})
    model.is_active = True
    db.commit()

    # 通知 yolo_service 重新加载
    from app.services.yolo_service import reload_model
    reload_model(os.path.join(MODEL_DIR, model.filename))

    return {"message": f"已切换到模型：{model.name}"}


@router.delete("/{model_id}")
def delete_model(
    model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    model = db.query(ModelFile).filter(
        ModelFile.id == model_id, ModelFile.user_id == current_user.id
    ).first()
    if not model:
        raise HTTPException(status_code=404, detail="模型不存在")

    path = os.path.join(MODEL_DIR, model.filename)
    if os.path.exists(path):
        os.remove(path)

    db.delete(model)
    db.commit()
    return {"message": "删除成功"}
