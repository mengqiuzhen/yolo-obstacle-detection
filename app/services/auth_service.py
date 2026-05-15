"""认证服务：注册、登录、token签发。"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import UserLogin, UserRegister


class AuthService:
    @staticmethod
    def register(db: Session, payload: UserRegister) -> User:
        existed = db.query(User).filter(User.username == payload.username).first()
        if existed:
            raise HTTPException(status_code=400, detail="用户名已存在")

        role = "admin" if payload.username.lower() == "admin" else "user"
        user = User(
            username=payload.username,
            password=hash_password(payload.password),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, payload: UserLogin) -> dict[str, str]:
        user = db.query(User).filter(User.username == payload.username).first()
        if not user or not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
            )
        return {
            "access_token": create_access_token(subject=user.username),
            "refresh_token": create_refresh_token(subject=user.username),
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> dict[str, str]:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="refresh_token无效")
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="refresh_token无效")
        return {
            "access_token": create_access_token(subject=username),
            "refresh_token": create_refresh_token(subject=username),
        }
