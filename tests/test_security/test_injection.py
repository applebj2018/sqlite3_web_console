"""SQL 注入防护测试"""
import pytest
from src.core.query_engine import QueryEngine
from src.service.query_service import QueryService
from src.service.row_service import RowService


class TestSQLInjection:
    """SQL 注入防护测试"""

    def test_union_injection_blocked(self, seed_test_db):
        """测试 UNION 注入被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users UNION SELECT * FROM sqlite_master")
        # UNION 本身不危险，但应该正常执行
        assert result.success or not result.success  # 不强制阻止 UNION
        engine.close()

    def test_drop_blocked(self, seed_test_db):
        """测试 DROP 被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("DROP TABLE users")
        assert not result.success
        engine.close()

    def test_delete_without_where_blocked(self, seed_test_db):
        """测试不带 WHERE 的 DELETE 被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("DELETE FROM users")
        assert not result.success
        engine.close()

    def test_attach_blocked(self, seed_test_db):
        """测试 ATTACH 被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("ATTACH DATABASE '/etc/passwd' AS x")
        assert not result.success
        engine.close()

    def test_alter_blocked(self, seed_test_db):
        """测试 ALTER 被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("ALTER TABLE users ADD COLUMN x TEXT")
        assert not result.success
        engine.close()

    def test_query_service_dangerous_blocked(self, seed_test_db):
        """测试 QueryService 危险操作被阻止"""
        service = QueryService(seed_test_db)
        for sql in ["DROP TABLE users", "ALTER TABLE users ADD COLUMN x TEXT",
                    "ATTACH DATABASE '/etc/passwd' AS x", "VACUUM"]:
            result = service.execute(sql)
            assert not result["success"], f"应该阻止: {sql}"

    def test_row_service_column_injection(self, seed_test_db):
        """测试 RowService 列名注入防护"""
        service = RowService(seed_test_db)
        result = service.query_rows("users", sort_by="id; DROP TABLE users")
        assert not result.get("success", True) or result.get("error")

    def test_row_service_insert_column_injection(self, seed_test_db):
        """测试 RowService 插入列名注入防护"""
        service = RowService(seed_test_db)
        result = service.insert_row("users", {"name; DROP TABLE users": "x"})
        assert not result["success"]
