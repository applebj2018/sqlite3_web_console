"""API 中间件 - 认证/日志/只读模式"""
import time
import base64
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse


logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """Basic Auth 中间件"""

    def __init__(self, app, password: str = None):
        super().__init__(app)
        self.password = password

    async def dispatch(self, request: Request, call_next):
        # 无密码则跳过认证
        if not self.password:
            return await call_next(request)

        # 静态文件跳过认证
        if request.url.path.startswith("/static/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Basic "):
            return JSONResponse(
                status_code=401,
                content={"error": "需要认证"},
                headers={"WWW-Authenticate": "Basic realm='SQLite Console'"}
            )

        try:
            credentials = base64.b64decode(auth_header[6:]).decode("utf-8")
            username, pwd = credentials.split(":", 1)
            if pwd != self.password:
                return JSONResponse(
                    status_code=401,
                    content={"error": "密码错误"}
                )
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"error": "认证格式错误"}
            )

        return await call_next(request)


class LoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        elapsed = time.time() - start_time
        logger.info(f"{request.method} {request.url.path} - {response.status_code} - {elapsed:.3f}s")
        return response


class ReadOnlyMiddleware(BaseHTTPMiddleware):
    """只读模式中间件 - 阻止写操作"""

    def __init__(self, app, read_only: bool = False):
        super().__init__(app)
        self.read_only = read_only

    async def dispatch(self, request: Request, call_next):
        if self.read_only and request.method in ("POST", "PUT", "PATCH", "DELETE"):
            return JSONResponse(
                status_code=403,
                content={"error": "只读模式不允许写入操作"}
            )
        return await call_next(request)
