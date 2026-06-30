"""数据库连接管理器测试"""
import pytest
import sqlite3
from src.core.db_manager import DatabaseManager


class TestDatabaseManager:
    """DatabaseManager 测试类"""

    def test_connect_and_close(self, test_db_path):
        """测试连接和关闭"""
        db = DatabaseManager(test_db_path)
        assert db.connection is not None
        db.close()

    def test_read_only_mode(self, seed_test_db):
        """测试只读模式"""
        db = DatabaseManager(seed_test_db, read_only=True)
        conn = db.get_connection()
        with pytest.raises(Exception):
            conn.execute("CREATE TABLE test_fail (id INTEGER)")
        db.close()

    def test_write_mode(self, test_db_path):
        """测试写入模式"""
        db = DatabaseManager(test_db_path)
        conn = db.get_connection()
        conn.execute("CREATE TABLE test_write (id INTEGER)")
        tables = db.execute_query("SELECT name FROM sqlite_master WHERE type='table'")
        assert any("test_write" in t["name"] for t in tables)
        db.close()

    def test_row_factory(self, seed_test_db):
        """测试行工厂返回字典"""
        db = DatabaseManager(seed_test_db)
        rows = db.execute_query("SELECT * FROM users LIMIT 1")
        assert isinstance(rows[0], dict)
        assert "id" in rows[0]
        assert "name" in rows[0]
        db.close()

    def test_execute_query(self, seed_test_db):
        """测试执行查询"""
        db = DatabaseManager(seed_test_db)
        rows = db.execute_query("SELECT COUNT(*) as cnt FROM users")
        assert rows[0]["cnt"] == 50
        db.close()

    def test_execute_with_params(self, seed_test_db):
        """测试参数化查询"""
        db = DatabaseManager(seed_test_db)
        rows = db.execute_query("SELECT * FROM users WHERE id = ?", (1,))
        assert len(rows) == 1
        assert rows[0]["name"] == "User1"
        db.close()

    def test_connection_error(self):
        """测试无效路径"""
        with pytest.raises(FileNotFoundError):
            DatabaseManager("/nonexistent/path/to/db.sqlite")
