"""检测服务：文件保存、YOLO推理(多模型)、检测记录持久化、批量检测。"""
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

import cv2
from fastapi import HTTPException, UploadFile
from ultralytics import YOLO
from sqlalchemy.orm import Session

from app.core.config import MODEL_REGISTRY, settings
from app.models.detection_record import DetectionRecord
from app.models.user import User


class DetectionService:
    _models: dict[str, YOLO] = {}

    @classmethod
    def _get_model(cls, variant: str = "baseline") -> YOLO:
        if variant not in MODEL_REGISTRY:
            variant = "baseline"
        if variant not in cls._models:
            cls._models[variant] = YOLO(MODEL_REGISTRY[variant]["path"])
        return cls._models[variant]

    @staticmethod
    def get_model_info(variant: str) -> dict | None:
        return MODEL_REGISTRY.get(variant)

    @staticmethod
    def list_models() -> list[dict]:
        return [{"variant": k, **v} for k, v in MODEL_REGISTRY.items()]

    @staticmethod
    async def save_upload_file(file: UploadFile) -> tuple[str, str]:
        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)

        original_filename = file.filename or "unknown.jpg"
        ext = Path(original_filename).suffix.lower() or ".jpg"
        if ext not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            raise HTTPException(status_code=400, detail="仅支持图片格式(JPG/PNG/BMP/WebP)上传")

        filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}{ext}"
        save_path = upload_dir / filename

        content = await file.read()
        with open(save_path, "wb") as f:
            f.write(content)

        return str(save_path).replace("\\", "/"), original_filename

    @classmethod
    def yolo_infer(cls, image_path: str, variant: str = "baseline") -> dict[str, Any]:
        model = cls._get_model(variant)
        model_info = MODEL_REGISTRY.get(variant, {})

        t0 = time.perf_counter()
        results = model.predict(image_path, verbose=False)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        objects: list[dict[str, Any]] = []
        img_w = img_h = 0
        for result in results:
            names = result.names
            if hasattr(result, "orig_shape"):
                img_h, img_w = result.orig_shape
            for box in result.boxes:
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
                objects.append({
                    "label": names.get(cls_id, str(cls_id)),
                    "confidence": round(conf, 4),
                    "bbox": [x1, y1, x2, y2],
                })

            plotted = result.plot()
            vis_name = f"vis_{Path(image_path).name}"
            vis_path = str(Path(settings.upload_dir) / vis_name).replace("\\", "/")
            cv2.imwrite(vis_path, plotted)

        return {
            "image": image_path,
            "objects": objects,
            "count": len(objects),
            "visualized_image_path": vis_path,
            "inference_time_ms": elapsed_ms,
            "model_variant": variant,
            "model_name": model_info.get("name", variant),
            "image_width": img_w,
            "image_height": img_h,
        }

    @staticmethod
    def create_record(
        db: Session,
        user: User,
        image_path: str,
        infer_result: dict[str, Any],
        original_filename: str | None = None,
        batch_id: str | None = None,
    ):
        model_variant = infer_result.get("model_variant", "")
        model_name = infer_result.get("model_name", model_variant)
        count = infer_result.get("count", 0)
        inference_time = infer_result.get("inference_time_ms")

        summary = f"[{model_name}] 检测到 {count} 个目标"
        if inference_time is not None:
            summary += f" ({inference_time:.1f}ms)"

        record = DetectionRecord(
            user_id=user.id,
            original_image_path=image_path,
            visualized_image_path=infer_result.get("visualized_image_path", image_path),
            result_json=infer_result,
            summary=summary,
            model_variant=model_variant,
            inference_time_ms=inference_time,
            image_width=infer_result.get("image_width"),
            image_height=infer_result.get("image_height"),
            original_filename=original_filename,
            batch_id=batch_id,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def list_records(
        db: Session,
        user: User,
        keyword: str | None = None,
        model_variant: str | None = None,
    ):
        query = db.query(DetectionRecord).order_by(DetectionRecord.created_at.desc())
        if user.role != "admin":
            query = query.filter(DetectionRecord.user_id == user.id)
        if keyword:
            query = query.filter(DetectionRecord.summary.like(f"%{keyword}%"))
        if model_variant:
            query = query.filter(DetectionRecord.model_variant == model_variant)
        return query.all()

    @staticmethod
    def list_records_by_batch(db: Session, user: User, batch_id: str):
        query = db.query(DetectionRecord).filter(
            DetectionRecord.batch_id == batch_id
        ).order_by(DetectionRecord.created_at.desc())
        if user.role != "admin":
            query = query.filter(DetectionRecord.user_id == user.id)
        return query.all()

    @staticmethod
    def list_record_groups(
        db: Session,
        user: User,
        keyword: str | None = None,
        model_variant: str | None = None,
    ):
        query = db.query(DetectionRecord).order_by(DetectionRecord.created_at.desc())
        if user.role != "admin":
            query = query.filter(DetectionRecord.user_id == user.id)
        if keyword:
            query = query.filter(DetectionRecord.summary.like(f"%{keyword}%"))
        if model_variant:
            query = query.filter(DetectionRecord.model_variant == model_variant)
        records = query.all()

        # Group records by batch_id
        groups: dict[str, list] = {}
        singles: list = []
        for r in records:
            if r.batch_id:
                groups.setdefault(r.batch_id, []).append(r)
            else:
                singles.append(r)

        result: list[dict] = []

        # Batch groups
        for bid, recs in groups.items():
            recs_sorted = sorted(recs, key=lambda x: x.created_at, reverse=True)
            obj_count = sum((r.result_json or {}).get("count", 0) for r in recs_sorted)
            model = recs_sorted[0].model_variant or "unknown"
            t0 = recs_sorted[0]
            result.append({
                "group_id": bid,
                "type": "batch",
                "batch_id": bid,
                "record_count": len(recs_sorted),
                "model_variant": model,
                "created_at": t0.created_at,
                "thumbnail_path": t0.visualized_image_path,
                "summary": f"{len(recs_sorted)}张图片 · {model} · 共{obj_count}个目标",
                "records": recs_sorted,
            })

        # Single groups
        for r in singles:
            obj_count = (r.result_json or {}).get("count", 0)
            result.append({
                "group_id": f"single_{r.id}",
                "type": "single",
                "batch_id": None,
                "record_count": 1,
                "model_variant": r.model_variant,
                "created_at": r.created_at,
                "thumbnail_path": r.visualized_image_path,
                "summary": r.summary or f"检测记录 #{r.id}",
                "records": [r],
            })

        # Sort all groups by created_at desc
        result.sort(key=lambda g: g["created_at"], reverse=True)
        return result
