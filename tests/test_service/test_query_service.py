"""查询服务测试"""
import pytest
from src.service.query_service import QueryService


class TestQueryService:
    """QueryService 测试类"""

    def test_execute_query(self, seed_test_db):
        """测试执行查询"""
        service = QueryService(seed_test_db)
        result = service.execute("SELECT COUNT(*) as cnt FROM users")
        assert result["success"]
        assert result["rows"][0]["cnt"] == 50

    def test_execute_query_paginated(self, seed_test_db):
        """测试查询结果分页"""
        service = QueryService(seed_test_db)
        result = service.execute("SELECT * FROM users", page=1, page_size=10)
        assert result["success"]
        assert len(result["rows"]) == 10
        assert result["total"] == 50
        assert result["page"] == 1
        assert result["total_pages"] == 5

        result2 = service.execute("SELECT * FROM users", page=3, page_size=10)
        assert result2["page"] == 3
        assert len(result2["rows"]) == 10

    def test_execute_dangerous_query(self, seed_test_db):
        """测试危险查询被阻止"""
        service = QueryService(seed_test_db)
        result = service.execute("DROP TABLE users")
        assert not result["success"]

    def test_read_only_query(self, seed_test_db):
        """测试只读模式"""
        service = QueryService(seed_test_db, read_only=True)
        result = service.execute("SELECT * FROM users LIMIT 1")
        assert result["success"]
        write_result = service.execute("INSERT INTO users (name, email, age) VALUES ('x','x@x.com',1)")
        assert not write_result["success"]
