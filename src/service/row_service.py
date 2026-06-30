"""行数据服务 - 分页/排序/搜索/CRUD"""
import re
from typing import Optional, Dict, Any, List
from src.core.db_manager import DatabaseManager
from src.core.schema_inspector import SchemaInspector


class RowService:
    """行数据 CRUD 服务"""

    # 合法的列名字符正则
    VALID_COLUMN_PATTERN = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')

    def __init__(self, db_path: str, read_only: bool = False, page_size: int = 25):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.inspector = SchemaInspector(db_path)
        self.default_page_size = page_size
        self.read_only = read_only

    def query_rows(self, table_name: str, page: int = 1, page_size: int = None,
                   sort_by: str = None, sort_order: str = "asc",
                   search: str = None) -> Dict[str, Any]:
        """分页查询行数据

        Args:
            table_name: 表名
            page: 页码（从1开始）
            page_size: 每页行数
            sort_by: 排序列名
            sort_order: 排序方向 asc/desc
            search: 搜索关键词

        Returns:
            包含 rows, total, page, page_size, total_pages 的字典
        """
        if page_size is None:
            page_size = self.default_page_size

        # 验证表存在
        if table_name not in self.inspector.get_tables():
            return {"success": False, "error": f"表不存在: {table_name}"}

        # 验证排序列
        if sort_by and not self._validate_column(table_name, sort_by):
            return {"success": False, "error": f"无效排序列: {sort_by}"}

        # 构建查询
        offset = (page - 1) * page_size
        where_clause = ""
        params = []

        if search:
            columns = self._get_valid_columns(table_name)
            search_conditions = [f"[{col}] LIKE ?" for col in columns]
            where_clause = f"WHERE ({' OR '.join(search_conditions)})"
            search_params = [f"%{search}%" for _ in columns]
            params.extend(search_params)

        # 获取总数
        count_sql = f"SELECT COUNT(*) as cnt FROM [{table_name}] {where_clause}"
        count_result = self.db.execute_query(count_sql, tuple(params))
        total = count_result[0]["cnt"] if count_result else 0

        # 构建排序
        order_clause = ""
        if sort_by:
            sort_order = "DESC" if sort_order.upper() == "DESC" else "ASC"
            order_clause = f"ORDER BY [{sort_by}] {sort_order}"

        # 获取数据
        data_sql = f"SELECT * FROM [{table_name}] {where_clause} {order_clause} LIMIT ? OFFSET ?"
        data_params = params + [page_size, offset]
        rows = self.db.execute_query(data_sql, tuple(data_params))

        return {
            "success": True,
            "rows": rows,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
        }

    def insert_row(self, table_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """插入新行"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        columns = list(data.keys())
        # 验证列名
        for col in columns:
            if not self.VALID_COLUMN_PATTERN.match(col):
                return {"success": False, "error": f"无效列名: {col}"}

        placeholders = ", ".join(["?" for _ in columns])
        col_names = ", ".join([f"[{c}]" for c in columns])
        sql = f"INSERT INTO [{table_name}] ({col_names}) VALUES ({placeholders})"

        try:
            conn = self.db.get_connection()
            cursor = conn.execute(sql, list(data.values()))
            conn.commit()
            return {"success": True, "rowid": cursor.lastrowid}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def update_row(self, table_name: str, rowid: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """更新行数据"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        # 获取主键
        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return {"success": False, "error": "表不存在"}

        pk_columns = schema.get("primary_keys", [])
        if not pk_columns:
            return {"success": False, "error": "表没有主键"}

        pk = pk_columns[0]
        # 验证列名
        for col in data.keys():
            if not self.VALID_COLUMN_PATTERN.match(col):
                return {"success": False, "error": f"无效列名: {col}"}

        set_clause = ", ".join([f"[{k}] = ?" for k in data.keys()])
        sql = f"UPDATE [{table_name}] SET {set_clause} WHERE [{pk}] = ?"
        params = list(data.values()) + [rowid]

        try:
            self.db.execute_update(sql, tuple(params))
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_row(self, table_name: str, rowid: int) -> Dict[str, Any]:
        """删除行"""
        if self.read_only:
            return {"success": False, "error": "只读模式不允许写入"}

        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return {"success": False, "error": "表不存在"}

        pk_columns = schema.get("primary_keys", [])
        if not pk_columns:
            return {"success": False, "error": "表没有主键"}

        pk = pk_columns[0]
        sql = f"DELETE FROM [{table_name}] WHERE [{pk}] = ?"

        try:
            self.db.execute_update(sql, (rowid,))
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _validate_column(self, table_name: str, column_name: str) -> bool:
        """验证列名是否合法"""
        if not self.VALID_COLUMN_PATTERN.match(column_name):
            return False
        columns = self._get_valid_columns(table_name)
        return column_name in columns

    def _get_valid_columns(self, table_name: str) -> List[str]:
        """获取表的所有列名"""
        schema = self.inspector.get_table_schema(table_name)
        if not schema:
            return []
        return [c["name"] for c in schema["columns"]]

    def close(self):
        """关闭连接"""
        self.db.close()
        self.inspector.close()
