"""检测记录Schema定义。"""
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class DetectionResultOut(BaseModel):
    id: int
    user_id: int
    original_image_path: str
    visualized_image_path: str
    result_json: dict[str, Any]
    summary: str | None = None
    model_variant: str | None = None
    inference_time_ms: float | None = None
    image_width: int | None = None
    image_height: int | None = None
    original_filename: str | None = None
    batch_id: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True, "protected_namespaces": ()}


class ModelInfo(BaseModel):
    variant: str
    name: str
    classes: int
    params: str
    gflops: float
    mAP50: float
    mAP50_95: float
    description: str
    dataset: str


class BatchDetectionResult(BaseModel):
    total: int
    success: int
    failed: int
    records: list[DetectionResultOut]


class RecordGroupOut(BaseModel):
    group_id: str
    type: Literal["batch", "single"]
    batch_id: str | None = None
    record_count: int
    model_variant: str | None = None
    created_at: datetime
    thumbnail_path: str | None = None
    summary: str
    records: list[DetectionResultOut]

    model_config = {"from_attributes": True}


class RecordGroupResponse(BaseModel):
    groups: list[RecordGroupOut]
    total_groups: int


class CompareResult(BaseModel):
    image_count: int
    variants: list[str]
    results: dict[str, Any]  # variant -> {model_name, records, avg_time_ms, total_objects}
