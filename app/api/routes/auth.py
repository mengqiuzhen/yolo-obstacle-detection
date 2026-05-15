"""认证路由：注册、登录、刷新token、当前用户信息。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.response import Resp
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import RefreshTokenRequest, TokenPairResponse, UserLogin, UserRegister
from app.schemas.user import UserOut
from app.services.auth_service import AuthService


router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register", summary="用户注册")
def register(payload: UserRegister, db: Session = Depends(get_db)):
    user = AuthService.register(db, payload)
    return Resp.ok(data=UserOut.model_validate(user).model_dump(), message="注册成功")


@router.post("/login", summary="用户登录")
def login(payload: UserLogin, db: Session = Depends(get_db)):
    token_pair = AuthService.login(db, payload)
    return Resp.ok(data=TokenPairResponse(**token_pair).model_dump(), message="登录成功")


@router.post("/refresh", summary="刷新Access Token")
def refresh_token(payload: RefreshTokenRequest):
    token_pair = AuthService.refresh_access_token(payload.refresh_token)
    return Resp.ok(data=TokenPairResponse(**token_pair).model_dump(), message="刷新成功")


@router.get("/me", summary="当前登录用户")
def me(current_user: User = Depends(get_current_user)):
    return Resp.ok(data=UserOut.model_validate(current_user).model_dump())
