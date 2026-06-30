"""表管理服务 - 业务逻辑层"""
from typing import Optional, List, Dict, Any
from src.core.schema_inspector import SchemaInspector


class TableService:
    """表管理服务"""

    def __init__(self, db_path: str):
        self.inspector = SchemaInspector(db_path)

    def list_tables(self, with_counts: bool = False) -> List[Dict[str, Any]]:
        """获取表列表

        Args:
            with_counts: 是否包含行数统计

        Returns:
            表信息列表
        """
        tables = self.inspector.get_tables()
        if with_counts:
            counts = self.inspector.get_table_counts()
            return [{"name": t, "row_count": counts.get(t, 0)} for t in tables]
        return [{"name": t} for t in tables]

    def get_table_detail(self, table_name: str) -> Optional[Dict[str, Any]]:
        """获取表详细信息"""
        return self.inspector.get_table_schema(table_name)

    def search_tables(self, keyword: str) -> List[Dict[str, str]]:
        """按关键词搜索表名"""
        tables = self.inspector.get_tables()
        keyword_lower = keyword.lower()
        matched = [{"name": t} for t in tables if keyword_lower in t.lower()]
        return matched

    def get_database_overview(self) -> Dict[str, Any]:
        """获取数据库概览"""
        return self.inspector.get_database_info()

    def close(self):
        """关闭连接"""
        self.inspector.close()
