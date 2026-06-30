"""表管理服务测试"""
import pytest
from src.service.table_service import TableService


class TestTableService:
    """TableService 测试类"""

    def test_list_tables(self, seed_test_db):
        """测试获取表列表"""
        service = TableService(seed_test_db)
        tables = service.list_tables()
        assert "users" in [t["name"] for t in tables]
        assert "orders" in [t["name"] for t in tables]

    def test_list_tables_with_counts(self, seed_test_db):
        """测试带行数的表列表"""
        service = TableService(seed_test_db)
        tables = service.list_tables(with_counts=True)
        user_table = next((t for t in tables if t["name"] == "users"), None)
        assert user_table is not None
        assert user_table["row_count"] == 50

    def test_get_table_detail(self, seed_test_db):
        """测试获取表详情"""
        service = TableService(seed_test_db)
        detail = service.get_table_detail("users")
        assert detail["name"] == "users"
        assert len(detail["columns"]) > 0
        assert "primary_keys" in detail

    def test_search_tables(self, seed_test_db):
        """测试表搜索"""
        service = TableService(seed_test_db)
        results = service.search_tables("user")
        assert any("users" in t["name"] for t in results)

    def test_nonexistent_table(self, seed_test_db):
        """测试不存在的表"""
        service = TableService(seed_test_db)
        detail = service.get_table_detail("nonexistent")
        assert detail is None

    def test_get_database_overview(self, seed_test_db):
        """测试数据库概览"""
        service = TableService(seed_test_db)
        overview = service.get_database_overview()
        assert overview["table_count"] >= 2
