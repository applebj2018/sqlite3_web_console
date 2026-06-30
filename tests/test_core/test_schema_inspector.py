"""Schema 检查器测试"""
import pytest
from src.core.schema_inspector import SchemaInspector


class TestSchemaInspector:
    """SchemaInspector 测试类"""

    def test_get_tables(self, seed_test_db):
        """测试获取表列表"""
        inspector = SchemaInspector(seed_test_db)
        tables = inspector.get_tables()
        assert "users" in tables
        assert "orders" in tables
        assert len(tables) >= 2

    def test_get_table_schema(self, seed_test_db):
        """测试获取表结构"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("users")
        assert schema["name"] == "users"
        assert len(schema["columns"]) > 0
        col_names = [c["name"] for c in schema["columns"]]
        assert "id" in col_names
        assert "name" in col_names
        assert "email" in col_names

    def test_get_primary_keys(self, seed_test_db):
        """测试获取主键"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("users")
        pks = schema.get("primary_keys", [])
        assert "id" in pks

    def test_get_row_count(self, seed_test_db):
        """测试获取行数统计"""
        inspector = SchemaInspector(seed_test_db)
        counts = inspector.get_table_counts()
        assert counts["users"] == 50
        assert counts["orders"] == 100

    def test_get_indexes(self, seed_test_db):
        """测试获取索引"""
        inspector = SchemaInspector(seed_test_db)
        indexes = inspector.get_indexes("users")
        assert isinstance(indexes, list)

    def test_nonexistent_table(self, seed_test_db):
        """测试不存在的表"""
        inspector = SchemaInspector(seed_test_db)
        schema = inspector.get_table_schema("nonexistent")
        assert schema is None

    def test_get_database_info(self, seed_test_db):
        """测试获取数据库概览信息"""
        inspector = SchemaInspector(seed_test_db)
        info = inspector.get_database_info()
        assert info["table_count"] >= 2
        assert "total_rows" in info
