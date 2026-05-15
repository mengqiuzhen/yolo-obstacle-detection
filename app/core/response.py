"""统一响应封装。"""
from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


class Resp:
    @staticmethod
    def ok(data: Any = None, message: str = "success", code: int = 0, status_code: int = 200):
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder({"code": code, "message": message, "data": data}),
        )

    @staticmethod
    def fail(message: str = "error", code: int = 1, data: Any = None, status_code: int = 400):
        return JSONResponse(
            status_code=status_code,
            content=jsonable_encoder({"code": code, "message": message, "data": data}),
        )
