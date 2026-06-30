"""中间件测试"""
import pytest
from httpx import ASGITransport, AsyncClient
from fastapi import FastAPI
from src.api.middleware import AuthMiddleware, ReadOnlyMiddleware


async def test_auth_required():
    """测试需要认证"""
    app = FastAPI()
    app.add_middleware(AuthMiddleware, password="secret")

    @app.get("/test")
    async def test_endpoint():
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/test")
        assert resp.status_code == 401
        resp2 = await client.get("/test", headers={"Authorization": "Basic " + __import__('base64').b64encode(b"admin:secret").decode()})
        assert resp2.status_code == 200


async def test_no_auth_when_empty():
    """测试无密码时不需要认证"""
    app = FastAPI()
    app.add_middleware(AuthMiddleware, password=None)

    @app.get("/test")
    async def test_endpoint():
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/test")
        assert resp.status_code == 200


async def test_readonly_blocks_write():
    """测试只读模式阻止写操作"""
    app = FastAPI()
    app.add_middleware(ReadOnlyMiddleware, read_only=True)

    @app.post("/test")
    async def test_endpoint():
        return {"ok": True}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/test")
        assert resp.status_code == 403
