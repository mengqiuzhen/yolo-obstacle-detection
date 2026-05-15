"""用户管理路由：admin可查看与删除用户。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.response import Resp
from app.db.session import get_db
from app.schemas.user import UserOut
from app.services.user_service import UserService


router = APIRouter(prefix="/api/users", tags=["用户管理"])


@router.get("", summary="查看所有用户（admin）")
def list_users(_: object = Depends(require_admin), db: Session = Depends(get_db)):
    users = UserService.list_users(db)
    return Resp.ok(data=[UserOut.model_validate(i).model_dump() for i in users])


@router.delete("/{user_id}", summary="删除用户（admin）")
def delete_user(user_id: int, _admin=Depends(require_admin), db: Session = Depends(get_db)):
    UserService.delete_user(db, user_id)
    return Resp.ok(message="删除成功")
