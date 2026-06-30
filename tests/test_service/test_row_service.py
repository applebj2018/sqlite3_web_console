"""行服务测试"""
import pytest
from src.service.row_service import RowService


class TestRowService:
    """RowService 测试类"""

    def test_query_rows_page1(self, seed_test_db):
        """测试第一页数据"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10)
        assert result["total"] == 50
        assert result["page"] == 1
        assert result["page_size"] == 10
        assert result["total_pages"] == 5
        assert len(result["rows"]) == 10

    def test_query_rows_page2(self, seed_test_db):
        """测试第二页数据"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=2, page_size=10)
        assert result["page"] == 2
        assert len(result["rows"]) == 10

    def test_query_rows_sort_asc(self, seed_test_db):
        """测试升序排序"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10, sort_by="id", sort_order="asc")
        ids = [r["id"] for r in result["rows"]]
        assert ids == sorted(ids)

    def test_query_rows_sort_desc(self, seed_test_db):
        """测试降序排序"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", page=1, page_size=10, sort_by="id", sort_order="desc")
        ids = [r["id"] for r in result["rows"]]
        assert ids == sorted(ids, reverse=True)

    def test_query_rows_search(self, seed_test_db):
        """测试搜索功能"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", search="User1")
        assert all("User1" in r.get("name", "") for r in result["rows"])

    def test_insert_row(self, seed_test_db):
        """测试插入新行"""
        service = RowService(seed_test_db)
        new_row = {"name": "NewUser", "email": "new@test.com", "age": 30}
        result = service.insert_row("users", new_row)
        assert result["success"]
        assert result["rowid"] > 0

    def test_update_row(self, seed_test_db):
        """测试更新行"""
        service = RowService(seed_test_db)
        updates = {"name": "UpdatedName", "age": 99}
        result = service.update_row("users", 1, updates)
        assert result["success"]
        rows = service.query_rows("users", page=1, page_size=100)
        user = next((r for r in rows["rows"] if r["id"] == 1), None)
        assert user["name"] == "UpdatedName"

    def test_delete_row(self, seed_test_db):
        """测试删除行"""
        service = RowService(seed_test_db)
        # 从 orders 表删除（无外键依赖）
        result = service.delete_row("orders", 1)
        assert result["success"]
        rows = service.query_rows("orders", page=1, page_size=100)
        assert not any(r["id"] == 1 for r in rows["rows"])

    def test_invalid_sort_column(self, seed_test_db):
        """测试无效排序列"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="nonexistent_column")
        assert not result.get("success", True) or result.get("error")

    def test_column_validation(self, seed_test_db):
        """测试列名验证防止注入"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="id; DROP TABLE users")
        assert not result.get("success", True) or result.get("error")
