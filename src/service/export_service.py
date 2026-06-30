"""数据导出服务 - CSV/JSON/SQL"""
import csv
import json
import io
from typing import Optional
from src.core.db_manager import DatabaseManager
from src.core.schema_inspector import SchemaInspector


class ExportService:
    """数据导出服务"""

    def __init__(self, db_path: str):
        self.db = DatabaseManager(db_path, read_only=True)
        self.inspector = SchemaInspector(db_path)

    def export_csv(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 CSV 格式"""
        rows = self._get_export_rows(table_name, limit, where)
        if not rows:
            return ""

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()

    def export_json(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 JSON 格式"""
        rows = self._get_export_rows(table_name, limit, where)
        return json.dumps(rows, ensure_ascii=False, indent=2)

    def export_sql(self, table_name: str, limit: int = 10000, where: str = "") -> str:
        """导出为 SQL INSERT 语句"""
        rows = self._get_export_rows(table_name, limit, where)
        if not rows:
            return ""

        lines = []
        for row in rows:
            values = ", ".join(self._sql_value(v) for v in row.values())
            cols = ", ".join(f"[{k}]" for k in row.keys())
            lines.append(f"INSERT INTO [{table_name}] ({cols}) VALUES ({values});")
        return "\n".join(lines)

    def _get_export_rows(self, table_name: str, limit: int, where: str) -> list:
        """获取导出数据"""
        where_clause = f"WHERE {where}" if where else ""
        sql = f"SELECT * FROM [{table_name}] {where_clause} LIMIT {limit}"
        return self.db.execute_query(sql)

    def _sql_value(self, value) -> str:
        """SQL 值格式化"""
        if value is None:
            return "NULL"
        if isinstance(value, (int, float)):
            return str(value)
        return f"'{str(value).replace(chr(39), chr(39)+chr(39))}'"

    def close(self):
        """关闭连接"""
        self.db.close()
        self.inspector.close()
