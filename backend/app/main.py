from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.db.database import init_db
from app.api import auth, detect, user, model_mgr

app = FastAPI(title="麦穗头部检测系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8099"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(detect.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(model_mgr.router, prefix="/api")

# 静态文件
for d in [settings.UPLOAD_DIR, settings.RESULT_DIR,
          os.path.join(settings.UPLOAD_DIR, "avatars"),
          os.path.join(settings.UPLOAD_DIR, "videos"),
          "weights"]:
    os.makedirs(d, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
app.mount("/results", StaticFiles(directory=settings.RESULT_DIR), name="results")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def root():
    return {"message": "麦穗头部检测系统 API"}
