"""应用配置：集中管理环境变量、模型注册表与默认配置。"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "动平台障碍物识别系统"
    app_version: str = "2.0.0"
    debug: bool = True

    # MySQL 连接，通过环境变量 DATABASE_URL 覆盖
    # 示例：mysql+pymysql://user:password@127.0.0.1:3306/obstacle_db
    database_url: str = ""

    # JWT，通过环境变量 JWT_SECRET_KEY 覆盖
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # 文件上传
    upload_dir: str = "static/uploads"

    # YOLO 默认模型
    yolo_model_path: str = "weights/yolov8n.pt"
    yolo_model_variant: str = "baseline"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

# ============================================================
# 可用模型注册表 — 前端模型选择器数据源
# ============================================================
MODEL_REGISTRY: dict[str, dict] = {
    "yolov8n_original": {
        "name": "YOLOv8n 官方原版",
        "path": "weights/yolov8n.pt",
        "classes": 80,
        "params": "3.16M",
        "gflops": 8.9,
        "mAP50": 0.531,
        "mAP50_95": 0.373,
        "description": "Ultralytics官方预训练YOLOv8n，COCO 80类，未微调",
        "dataset": "COCO 2017 (80类)",
    },
    "baseline": {
        "name": "YOLOv8n Baseline（自训）",
        "path": "weights/baseline/best.pt",
        "classes": 80,
        "params": "3.16M",
        "gflops": 8.9,
        "mAP50": 0.513,
        "mAP50_95": 0.362,
        "description": "标准YOLOv8n，100轮重训（控制训练条件做公平对比）",
        "dataset": "COCO 2017 (80类)",
    },
    "ghost": {
        "name": "YOLOv8n-Ghost",
        "path": "weights/ghost/best.pt",
        "classes": 80,
        "params": "1.87M",
        "gflops": 5.8,
        "mAP50": 0.400,
        "mAP50_95": 0.267,
        "description": "Ghost模块替换骨干+颈部，COCO 80类，100轮有效训练",
        "dataset": "COCO 2017 (80类)",
    },
    "ghost_lite": {
        "name": "YOLOv8n-Ghost-Lite",
        "path": "weights/ghost_lite/weights/best.pt",
        "classes": 80,
        "params": "1.06M",
        "gflops": 4.0,
        "mAP50": 0.333,
        "mAP50_95": 0.215,
        "description": "Ghost+通道宽度深度削减，COCO 80类，93轮有效训练",
        "dataset": "COCO 2017 (80类)",
    },
    "ghost_lite_obstacle": {
        "name": "Ghost-Lite 障碍物12类",
        "path": "weights/ghost_lite_obstacle/weights/best.pt",
        "classes": 12,
        "params": "1.06M",
        "gflops": 3.7,
        "mAP50": 0.402,
        "mAP50_95": 0.261,
        "description": "Ghost-Lite架构，COCO障碍物12类子集，AdamW+cos_lr",
        "dataset": "COCO障碍物12类子集",
    },
    "ghost_lite_eca_obstacle": {
        "name": "Ghost-Lite+ECA 障碍物12类",
        "path": "weights/ghost_lite_eca_obstacle/weights/best.pt",
        "classes": 12,
        "params": "1.06M",
        "gflops": 3.7,
        "mAP50": 0.377,
        "mAP50_95": 0.242,
        "description": "Ghost-Lite+ECA注意力，COCO障碍物12类子集，消融实验",
        "dataset": "COCO障碍物12类子集",
    },
}
