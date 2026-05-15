"""模型聚合导入，便于创建表时统一注册。"""
from app.models.user import User
from app.models.detection_record import DetectionRecord

__all__ = ["User", "DetectionRecord"]
