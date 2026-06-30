"""SQL 查询服务 - 支持分页返回大量结果"""
from typing import Dict, Any, Optional
from src.core.db_manager import DatabaseManager


class QueryService:
    """SQL 查询执行服务

    支持分页: 当查询结果超过 page_size 时，自动分页返回。
    前端通过 page/page_size 参数控制翻页。
    """

    def __init__(self, db_path: str, read_only: bool = False,
                 timeout: int = 30, default_page_size: int = 100):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.read_only = read_only
        self.timeout = timeout
        self.default_page_size = default_page_size

    def execute(self, sql: str, page: int = 1, page_size: int = None) -> Dict[str, Any]:
        """执行 SQL 查询，支持分页

        Args:
            sql: SQL 查询语句
            page: 页码（从1开始）
            page_size: 每页行数

        Returns:
            包含 rows, total, page, page_size, total_pages 的字典
        """
        if page_size is None:
            page_size = self.default_page_size

        sql_upper = sql.strip().upper()

        # 安全检查
        dangerous = ["DROP", "ALTER", "ATTACH", "DETACH", "VACUUM", "REINDEX"]
        for kw in dangerous:
            if sql_upper.startswith(kw):
                return {"success": False, "error": f"安全拦截: 不允许 {kw} 操作"}

        if sql_upper.startswith("DELETE") and "WHERE" not in sql_upper:
            return {"success": False, "error": "安全拦截: DELETE 必须带 WHERE 条件"}

        if self.read_only and any(sql_upper.startswith(kw) for kw in
                ["INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER"]):
            return {"success": False, "error": "只读模式不允许写入操作"}

        try:
            is_select = sql_upper.startswith("SELECT")

            if is_select:
                # 如果 SQL 已包含 LIMIT/ORDER BY，直接执行并手动分页
                has_limit = "LIMIT" in sql_upper
                has_order = "ORDER BY" in sql_upper

                if has_limit:
                    # SQL 已有限制，直接执行
                    all_rows = self.db.execute_query(sql)
                    total = len(all_rows)
                    offset = (page - 1) * page_size
                    rows = all_rows[offset:offset + page_size]
                    columns = list(rows[0].keys()) if rows else []
                    return {
                        "success": True, "rows": rows, "columns": columns,
                        "total": total, "page": page, "page_size": page_size,
                        "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
                    }

                # 尝试用子查询计数
                try:
                    count_sql = f"SELECT COUNT(*) as cnt FROM ({sql}) as _cnt"
                    count_rows = self.db.execute_query(count_sql)
                    total = count_rows[0]["cnt"] if count_rows else 0
                except Exception:
                    # 子查询计数失败，直接执行获取所有结果
                    all_rows = self.db.execute_query(sql)
                    total = len(all_rows)
                    offset = (page - 1) * page_size
                    rows = all_rows[offset:offset + page_size]
                    columns = list(rows[0].keys()) if rows else []
                    return {
                        "success": True, "rows": rows, "columns": columns,
                        "total": total, "page": page, "page_size": page_size,
                        "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
                    }

                offset = (page - 1) * page_size
                paged_sql = f"{sql.rstrip(';')} LIMIT ? OFFSET ?"
                rows = self.db.execute_query(paged_sql, (page_size, offset))
                columns = list(rows[0].keys()) if rows else []

                return {
                    "success": True, "rows": rows, "columns": columns,
                    "total": total, "page": page, "page_size": page_size,
                    "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
                }
            else:
                self.db.execute_update(sql)
                return {"success": True, "affected_rows": 1}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def close(self):
        """关闭连接"""
        self.db.close()
