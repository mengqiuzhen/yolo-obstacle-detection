"""检测路由：单张/批量上传检测、模型列表、检测记录管理、模型对比。"""
import uuid
from typing import List

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.core.config import MODEL_REGISTRY
from app.core.response import Resp
from app.db.session import get_db
from app.models.detection_record import DetectionRecord
from app.models.user import User
from app.schemas.detection import BatchDetectionResult, CompareResult, DetectionResultOut, ModelInfo, RecordGroupOut
from app.services.detection_service import DetectionService

router = APIRouter(prefix="/api/detections", tags=["检测"])


# ── 模型信息 ──────────────────────────────────────────────

@router.get("/models", summary="获取可用模型列表(含性能指标)")
def list_models():
    models = DetectionService.list_models()
    return Resp.ok(data=models)


@router.get("/models/compare", summary="模型性能对比数据")
def compare_models():
    items = []
    for variant, info in MODEL_REGISTRY.items():
        items.append({
            "variant": variant,
            "name": info["name"],
            "params": info["params"],
            "gflops": info["gflops"],
            "mAP50": info["mAP50"],
            "mAP50_95": info["mAP50_95"],
            "classes": info["classes"],
            "dataset": info["dataset"],
            "description": info["description"],
        })
    return Resp.ok(data=items)


# ── 单张检测 ──────────────────────────────────────────────

@router.post("/upload", summary="上传单张图片并检测")
async def upload_and_detect(
    file: UploadFile = File(...),
    variant: str = Form(default="baseline"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    image_path, original_filename = await DetectionService.save_upload_file(file)
    infer_result = DetectionService.yolo_infer(image_path, variant=variant)
    record = DetectionService.create_record(
        db, current_user, image_path, infer_result,
        original_filename=original_filename,
    )
    return Resp.ok(
        data={"record": DetectionResultOut.model_validate(record).model_dump()},
        message="检测完成",
    )


# ── 批量检测 ──────────────────────────────────────────────

@router.post("/upload/batch", summary="批量上传图片并检测")
async def upload_batch(
    files: List[UploadFile] = File(...),
    variant: str = Form(default="baseline"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    batch_id = uuid.uuid4().hex[:8]
    records: list = []
    success = 0
    failed = 0

    for file in files:
        try:
            image_path, original_filename = await DetectionService.save_upload_file(file)
            infer_result = DetectionService.yolo_infer(image_path, variant=variant)
            record = DetectionService.create_record(
                db, current_user, image_path, infer_result,
                original_filename=original_filename, batch_id=batch_id,
            )
            records.append(DetectionResultOut.model_validate(record).model_dump())
            success += 1
        except Exception:
            failed += 1

    return Resp.ok(
        data={
            "batch_id": batch_id,
            "total": len(files),
            "success": success,
            "failed": failed,
            "records": records,
        },
        message=f"批量检测完成: {success}/{len(files)} 成功",
    )


# ── 检测记录 ──────────────────────────────────────────────

@router.get("/records", summary="当前用户检测记录")
def list_records(
    keyword: str | None = Query(default=None),
    model_variant: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = DetectionService.list_records(
        db, current_user, keyword=keyword, model_variant=model_variant,
    )
    return Resp.ok(data=[DetectionResultOut.model_validate(i).model_dump() for i in records])


@router.get("/records/batch/{batch_id}", summary="按批次查询检测记录")
def list_batch_records(
    batch_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = DetectionService.list_records_by_batch(db, current_user, batch_id)
    return Resp.ok(data=[DetectionResultOut.model_validate(i).model_dump() for i in records])


@router.get("/records/admin", summary="管理员查看全部记录")
def list_records_admin(
    keyword: str | None = Query(default=None),
    model_variant: str | None = Query(default=None),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    from app.models.user import User as UserModel
    query = db.query(DetectionRecord, UserModel.username).join(
        UserModel, DetectionRecord.user_id == UserModel.id, isouter=True,
    ).order_by(DetectionRecord.created_at.desc())
    if keyword:
        query = query.filter(DetectionRecord.summary.like(f"%{keyword}%"))
    if model_variant:
        query = query.filter(DetectionRecord.model_variant == model_variant)
    rows = query.all()
    data = []
    for record, username in rows:
        item = DetectionResultOut.model_validate(record).model_dump()
        item["username"] = username
        data.append(item)
    return Resp.ok(data=data)


# ── 统计 ──────────────────────────────────────────────────

@router.get("/stats", summary="当前用户检测统计")
def user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    records = db.query(DetectionRecord).filter(
        DetectionRecord.user_id == current_user.id
    ).all()

    total = len(records)
    if total == 0:
        return Resp.ok(data={
            "total": 0, "avg_time_ms": 0, "by_model": {},
            "total_objects": 0, "avg_objects": 0,
        })

    times = [r.inference_time_ms for r in records if r.inference_time_ms]
    avg_time = round(sum(times) / len(times), 2) if times else 0
    by_model: dict[str, int] = {}
    total_objects = 0
    for r in records:
        mv = r.model_variant or "unknown"
        by_model[mv] = by_model.get(mv, 0) + 1
        total_objects += (r.result_json or {}).get("count", 0)

    return Resp.ok(data={
        "total": total,
        "avg_time_ms": avg_time,
        "by_model": by_model,
        "total_objects": total_objects,
        "avg_objects": round(total_objects / total, 1),
    })


# ── 记录分组 ──────────────────────────────────────────────

@router.get("/record-groups", summary="按批次分组获取检测记录")
def list_record_groups(
    keyword: str | None = Query(default=None),
    model_variant: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    groups = DetectionService.list_record_groups(
        db, current_user, keyword=keyword, model_variant=model_variant,
    )
    return Resp.ok(data={
        "groups": [RecordGroupOut(**g).model_dump() for g in groups],
        "total_groups": len(groups),
    })


# ── 多模型对比检测 ──────────────────────────────────────

@router.post("/compare", summary="多模型对比检测（同一数据多模型推理）")
async def compare_detect(
    files: List[UploadFile] = File(...),
    variants: List[str] = Form(default=[]),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not variants:
        return Resp.fail(message="请至少选择一个模型")
    if len(variants) > 6:
        return Resp.fail(message="最多选择6个模型")
    if len(files) > 50:
        return Resp.fail(message="对比模式最多支持50张图片")

    results: dict[str, dict] = {}
    for v in variants:
        if v not in MODEL_REGISTRY:
            continue
        model_info = MODEL_REGISTRY[v]
        records = []
        total_time = 0.0
        total_objs = 0
        for file in files:
            await file.seek(0)  # reset cursor for each variant
            try:
                image_path, orig_name = await DetectionService.save_upload_file(file)
                infer = DetectionService.yolo_infer(image_path, variant=v)
                rec = DetectionService.create_record(
                    db, current_user, image_path, infer,
                    original_filename=orig_name,
                )
                records.append(DetectionResultOut.model_validate(rec).model_dump())
                total_time += infer.get("inference_time_ms", 0)
                total_objs += infer.get("count", 0)
            except Exception:
                pass
        avg_time = round(total_time / len(records), 2) if records else 0
        results[v] = {
            "model_name": model_info["name"],
            "records": records,
            "avg_time_ms": avg_time,
            "total_objects": total_objs,
        }

    return Resp.ok(data={
        "image_count": len(files),
        "variants": [v for v in variants if v in results],
        "results": results,
    }, message="多模型对比检测完成")
