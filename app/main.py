"""FastAPI 应用入口：注册路由、静态资源、创建数据库表、自动迁移。"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.api.routes import auth, detection, users
from app.core.config import MODEL_REGISTRY, settings
from app.core.exceptions import register_exception_handlers
from app.db.base import Base
from app.db.session import engine
from app.models import DetectionRecord, User  # noqa: F401


def _migrate_detection_records():
    """自动迁移：为旧 detection_records 表添加 v2.0 新增字段。"""
    inspector = inspect(engine)
    if "detection_records" not in inspector.get_table_names():
        return
    existing = {c["name"] for c in inspector.get_columns("detection_records")}
    additions = [
        ("model_variant", "VARCHAR(50)"),
        ("inference_time_ms", "FLOAT"),
        ("image_width", "INTEGER"),
        ("image_height", "INTEGER"),
        ("original_filename", "VARCHAR(255)"),
        ("batch_id", "VARCHAR(20)"),
    ]
    with engine.connect() as conn:
        for col_name, col_type in additions:
            if col_name not in existing:
                conn.execute(text(
                    f"ALTER TABLE detection_records ADD COLUMN {col_name} {col_type}"
                ))
                print(f"[migrate] 添加字段: detection_records.{col_name}")
        conn.commit()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    description="本科毕业设计：动平台障碍物识别系统（工程化版本）",
)

# 初始化数据库表 + 自动迁移
Base.metadata.create_all(bind=engine)
_migrate_detection_records()

# 预加载所有模型（避免首次检测冷启动）
from app.services.detection_service import DetectionService
for variant_key in MODEL_REGISTRY:
    print(f"[preload] 加载模型: {variant_key} ({MODEL_REGISTRY[variant_key]['path']})", flush=True)
    DetectionService._get_model(variant_key)
print("[preload] 全部模型加载完成", flush=True)

# 全局异常处理
register_exception_handlers(app)

# 确保上传目录存在
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

# 挂载静态资源（React build目录）
Path("frontend/dist").mkdir(parents=True, exist_ok=True)
app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册API路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(detection.router)


@app.get("/{full_path:path}")
def spa_entry(full_path: str):
    index_file = Path("frontend/dist/index.html")
    if index_file.exists():
        return FileResponse(index_file)
    return {
        "code": 0,
        "message": "frontend/dist/index.html 不存在，请先构建前端",
        "data": {"path": full_path},
    }
