"""Schema 检查器 - 获取数据库结构信息"""
import os
from typing import Optional, List, Dict, Any
from src.core.db_manager import DatabaseManager


class SchemaInspector:
    """数据库 Schema 检查器"""

    def __init__(self, db_path: str):
        self.db = DatabaseManager(db_path, read_only=True)

    def get_tables(self) -> List[str]:
        """获取所有表名"""
        rows = self.db.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        return [r["name"] for r in rows]

    def get_table_schema(self, table_name: str) -> Optional[Dict[str, Any]]:
        """获取表的完整结构定义

        Returns:
            包含列定义、主键、外键、索引的字典，表不存在返回 None
        """
        tables = self.get_tables()
        if table_name not in tables:
            return None

        columns = self._get_columns(table_name)
        primary_keys = self._get_primary_keys(table_name)
        foreign_keys = self._get_foreign_keys(table_name)
        indexes = self.get_indexes(table_name)
        create_sql = self._get_create_sql(table_name)

        return {
            "name": table_name,
            "columns": columns,
            "primary_keys": primary_keys,
            "foreign_keys": foreign_keys,
            "indexes": indexes,
            "create_sql": create_sql,
            "row_count": self._get_row_count(table_name)
        }

    def get_table_counts(self) -> Dict[str, int]:
        """获取所有表的行数统计"""
        tables = self.get_tables()
        counts = {}
        for table in tables:
            counts[table] = self._get_row_count(table)
        return counts

    def get_indexes(self, table_name: str) -> List[Dict[str, str]]:
        """获取表的索引列表"""
        rows = self.db.execute_query(
            "SELECT name, sql FROM sqlite_master WHERE type='index' AND tbl_name=?",
            (table_name,)
        )
        return rows

    def get_database_info(self) -> Dict[str, Any]:
        """获取数据库概览信息"""
        tables = self.get_tables()
        counts = self.get_table_counts()
        file_size = os.path.getsize(self.db.db_path)
        return {
            "path": self.db.db_path,
            "file_size": file_size,
            "file_size_mb": round(file_size / (1024 * 1024), 2),
            "table_count": len(tables),
            "total_rows": sum(counts.values()),
            "tables": tables
        }

    def _get_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """获取列定义"""
        rows = self.db.execute_query(f"PRAGMA table_info('{table_name}')")
        return rows

    def _get_primary_keys(self, table_name: str) -> List[str]:
        """获取主键列名"""
        columns = self._get_columns(table_name)
        return [c["name"] for c in columns if c["pk"]]

    def _get_foreign_keys(self, table_name: str) -> List[Dict[str, str]]:
        """获取外键定义"""
        rows = self.db.execute_query(f"PRAGMA foreign_key_list('{table_name}')")
        return rows

    def _get_row_count(self, table_name: str) -> int:
        """获取表的行数"""
        rows = self.db.execute_query(f"SELECT COUNT(*) as cnt FROM [{table_name}]")
        return rows[0]["cnt"] if rows else 0

    def _get_create_sql(self, table_name: str) -> Optional[str]:
        """获取建表 SQL"""
        rows = self.db.execute_query(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        return rows[0]["sql"] if rows else None

    def close(self):
        """关闭连接"""
        self.db.close()
