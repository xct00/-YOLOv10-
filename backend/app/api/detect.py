import os
import uuid
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.models.detection import Detection
from app.schemas.detection import DetectResponse, HistoryResponse
from app.core.security import get_current_user
from app.core.config import settings
from app.services.yolo_service import run_detection, run_video_detection

router = APIRouter(prefix="/detect", tags=["检测"])

VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".wmv"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def _save_upload(file: UploadFile, subdir: str) -> tuple[str, str]:
    """保存上传文件，返回 (文件名, 本地路径)"""
    os.makedirs(subdir, exist_ok=True)
    ext = os.path.splitext(file.filename or "file")[1].lower() or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(subdir, filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return filename, path


def _build_record(user_id, detect_type, orig_filename, result_filename, boxes, confidence_avg) -> Detection:
    base = settings.BASE_URL
    if detect_type == "photo":
        src_url = f"{base}/uploads/{orig_filename}"
    else:
        src_url = f"{base}/uploads/videos/{orig_filename}"
    result_url = f"{base}/results/{result_filename}"
    
    # 使用 asdict 确保 dataclass 正确转换为字典
    from dataclasses import asdict
    boxes_dict = [asdict(b) for b in boxes]
    
    return Detection(
        user_id=user_id,
        detect_type=detect_type,
        image_url=src_url,
        result_image_url=result_url,
        count=len(boxes),
        confidence_avg=confidence_avg,
        boxes=boxes_dict,
    )


# ── 照片检测 ──────────────────────────────────────────────────────────────────
@router.post("/photo", response_model=DetectResponse)
async def detect_photo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in IMAGE_EXTS:
        raise HTTPException(status_code=400, detail="请上传图片文件（jpg/png/bmp 等）")

    os.makedirs(settings.RESULT_DIR, exist_ok=True)
    orig_filename, upload_path = _save_upload(file, settings.UPLOAD_DIR)
    result_filename = f"result_{orig_filename}"
    result_path = os.path.join(settings.RESULT_DIR, result_filename)

    boxes, confidence_avg = run_detection(upload_path, result_path)

    record = _build_record(current_user.id, "photo", orig_filename, result_filename, boxes, confidence_avg)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)


# ── 视频检测 ──────────────────────────────────────────────────────────────────
@router.post("/video", response_model=DetectResponse)
async def detect_video(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in VIDEO_EXTS:
        raise HTTPException(status_code=400, detail="请上传视频文件（mp4/avi/mov 等）")

    video_dir = os.path.join(settings.UPLOAD_DIR, "videos")
    os.makedirs(video_dir, exist_ok=True)
    os.makedirs(settings.RESULT_DIR, exist_ok=True)

    orig_filename, upload_path = _save_upload(file, video_dir)
    result_filename = f"result_{orig_filename}"
    result_path = os.path.join(settings.RESULT_DIR, result_filename)

    boxes, confidence_avg = run_video_detection(upload_path, result_path)

    record = _build_record(current_user.id, "video", orig_filename, result_filename, boxes, confidence_avg)
    db.add(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)


# ── 历史记录 ──────────────────────────────────────────────────────────────────
@router.get("/history", response_model=HistoryResponse)
def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    detect_type: str = Query("", description="photo/video，空则全部"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Detection).filter(Detection.user_id == current_user.id)
    if detect_type in ("photo", "video"):
        query = query.filter(Detection.detect_type == detect_type)
    total = query.count()
    items = query.order_by(Detection.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return HistoryResponse(items=[_to_response(r) for r in items], total=total)


@router.delete("/{record_id}")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = db.query(Detection).filter(
        Detection.id == record_id, Detection.user_id == current_user.id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(record)
    db.commit()
    return {"message": "删除成功"}


# ── 兼容旧接口 ────────────────────────────────────────────────────────────────
@router.post("", response_model=DetectResponse, include_in_schema=False)
async def detect_compat(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await detect_photo(file=file, db=db, current_user=current_user)


def _to_response(record: Detection) -> DetectResponse:
    from app.schemas.detection import BoundingBox
    boxes = [BoundingBox(**b) if isinstance(b, dict) else b for b in (record.boxes or [])]
    return DetectResponse(
        id=record.id,
        detect_type=record.detect_type or "photo",
        image_url=record.image_url,
        result_image_url=record.result_image_url,
        count=record.count,
        confidence_avg=record.confidence_avg,
        created_at=record.created_at,
        boxes=boxes,
    )
