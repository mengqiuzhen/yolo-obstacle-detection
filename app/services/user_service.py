"""用户管理服务：用户查询、删除。"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User


class UserService:
    @staticmethod
    def list_users(db: Session):
        return db.query(User).order_by(User.id.asc()).all()

    @staticmethod
    def delete_user(db: Session, user_id: int):
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        db.delete(user)
        db.commit()
