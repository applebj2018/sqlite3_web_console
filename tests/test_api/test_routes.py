"""API 路由测试"""
import pytest
from httpx import ASGITransport, AsyncClient
from fastapi import FastAPI
from src.api.routes import create_db_router


@pytest.fixture
async def api_client(seed_test_db):
    """创建测试 API 客户端"""
    app = FastAPI()
    router = create_db_router(seed_test_db, read_only=False, page_size=25)
    app.include_router(router, prefix="/api")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


async def test_get_db_info(api_client):
    """测试获取数据库信息"""
    resp = await api_client.get("/api/info")
    assert resp.status_code == 200
    data = resp.json()
    assert data["table_count"] >= 2


async def test_list_tables(api_client):
    """测试列出表"""
    resp = await api_client.get("/api/tables")
    assert resp.status_code == 200
    tables = resp.json()
    assert any(t["name"] == "users" for t in tables)
    assert any(t["name"] == "orders" for t in tables)


async def test_get_table_schema(api_client):
    """测试获取表结构"""
    resp = await api_client.get("/api/tables/users/schema")
    assert resp.status_code == 200
    schema = resp.json()
    assert schema["name"] == "users"
    assert len(schema["columns"]) > 0


async def test_get_table_rows(api_client):
    """测试分页获取表数据"""
    resp = await api_client.get("/api/tables/users/rows?page=1&page_size=10")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 50
    assert len(data["rows"]) == 10


async def test_get_table_rows_sort(api_client):
    """测试排序"""
    resp = await api_client.get("/api/tables/users/rows?page=1&page_size=10&sort_by=id&sort_order=desc")
    assert resp.status_code == 200
    data = resp.json()
    ids = [r["id"] for r in data["rows"]]
    assert ids == sorted(ids, reverse=True)


async def test_execute_query(api_client):
    """测试执行 SQL 查询"""
    resp = await api_client.post("/api/query", json={"sql": "SELECT COUNT(*) as cnt FROM users"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"]


async def test_insert_row(api_client):
    """测试插入行"""
    resp = await api_client.post("/api/tables/users/rows",
                                json={"data": {"name": "TestUser", "email": "test@test.com", "age": 25}})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"]


async def test_update_row(api_client):
    """测试更新行"""
    resp = await api_client.patch("/api/tables/users/rows/1",
                                  json={"data": {"name": "Updated"}})
    assert resp.status_code == 200


async def test_delete_row(api_client):
    """测试删除行"""
    resp = await api_client.delete("/api/tables/orders/rows/1")
    assert resp.status_code == 200


async def test_nonexistent_table(api_client):
    """测试不存在的表"""
    resp = await api_client.get("/api/tables/nonexistent/schema")
    assert resp.status_code == 404
