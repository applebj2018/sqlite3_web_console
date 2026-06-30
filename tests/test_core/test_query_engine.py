"""查询引擎测试"""
import pytest
from src.core.query_engine import QueryEngine, QueryResult


class TestQueryEngine:
    """QueryEngine 测试类"""

    def test_execute_select(self, seed_test_db):
        """测试 SELECT 查询"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users LIMIT 3")
        assert result.success
        assert len(result.rows) == 3
        assert len(result.columns) > 0
        engine.close()

    def test_execute_with_params(self, seed_test_db):
        """测试参数化查询"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("SELECT * FROM users WHERE age > ?", (30,))
        assert result.success
        assert all(r["age"] > 30 for r in result.rows)
        engine.close()

    def test_execute_insert(self, seed_test_db):
        """测试 INSERT 操作"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
                               ("Test", "test@test.com", 25))
        assert result.success
        assert result.affected_rows == 1
        engine.close()

    def test_execute_update(self, seed_test_db):
        """测试 UPDATE 操作"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("UPDATE users SET age = ? WHERE id = ?", (99, 1))
        assert result.success
        assert result.affected_rows == 1
        engine.close()

    def test_read_only_blocks_write(self, seed_test_db):
        """测试只读模式阻止写入"""
        engine = QueryEngine(seed_test_db, read_only=True)
        result = engine.execute("INSERT INTO users (name, email, age) VALUES ('x','x@x.com',1)")
        assert not result.success
        engine.close()

    def test_sql_injection_protection(self, seed_test_db):
        """测试 SQL 注入防护 - 危险语句被阻止"""
        engine = QueryEngine(seed_test_db)
        result = engine.execute("DROP TABLE users")
        assert not result.success
        engine.close()

    def test_dangerous_statements_blocked(self, seed_test_db):
        """测试其他危险语句"""
        engine = QueryEngine(seed_test_db)
        for sql in ["ALTER TABLE users ADD COLUMN x TEXT", "ATTACH DATABASE '/etc/passwd' AS x"]:
            result = engine.execute(sql)
            assert not result.success, f"应该阻止: {sql}"
        engine.close()

    def test_result_limit(self, seed_test_db):
        """测试结果行数限制"""
        engine = QueryEngine(seed_test_db, max_rows=10)
        result = engine.execute("SELECT * FROM users")
        assert len(result.rows) <= 10
        engine.close()
