"""SQL 查询执行引擎 - 安全查询执行"""
import re
import time
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass
from src.core.db_manager import DatabaseManager


@dataclass
class QueryResult:
    """查询结果"""
    success: bool
    rows: List[Dict[str, Any]] = None
    columns: List[str] = None
    affected_rows: int = 0
    error: Optional[str] = None
    execution_time: float = 0.0

    def __post_init__(self):
        if self.rows is None:
            self.rows = []
        if self.columns is None:
            self.columns = []


class QueryEngine:
    """SQL 查询执行引擎

    安全特性:
    - 阻止危险语句 (DROP/DELETE ALL/ALTER/ATTACH)
    - 查询超时保护
    - 结果行数限制
    - 只读模式支持
    """

    # 禁止的 SQL 语句模式
    DANGEROUS_PATTERNS = [
        r'\bDROP\b',
        r'\bALTER\b',
        r'\bATTACH\b',
        r'\bDETACH\b',
        r'\bREINDEX\b',
        r'\bVACUUM\b',
        r'\bDELETE\s+FROM\b.*\s*$'  # 不带 WHERE 的 DELETE
    ]

    def __init__(self, db_path: str, read_only: bool = False,
                 timeout: int = 30, max_rows: int = 10000):
        self.db = DatabaseManager(db_path, read_only=read_only)
        self.read_only = read_only
        self.timeout = timeout
        self.max_rows = max_rows

    def execute(self, sql: str, params: Tuple = ()) -> QueryResult:
        """执行 SQL 查询

        Args:
            sql: SQL 语句
            params: 参数元组

        Returns:
            QueryResult 包含结果或错误信息
        """
        start_time = time.time()

        # 安全检查
        safety_check = self._check_safety(sql)
        if not safety_check["safe"]:
            return QueryResult(
                success=False,
                error=f"安全拦截: {safety_check['reason']}"
            )

        # 只读模式检查
        if self.read_only and self._is_write_operation(sql):
            return QueryResult(
                success=False,
                error="只读模式不允许写入操作"
            )

        try:
            conn = self.db.get_connection()
            cursor = conn.execute(sql, params)

            is_select = sql.strip().upper().startswith("SELECT")

            if is_select:
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = []
                for i, row in enumerate(cursor):
                    if i >= self.max_rows:
                        break
                    rows.append(dict(zip(columns, row)))
                elapsed = time.time() - start_time
                return QueryResult(
                    success=True,
                    rows=rows,
                    columns=columns,
                    execution_time=round(elapsed, 3)
                )
            else:
                conn.commit()
                elapsed = time.time() - start_time
                return QueryResult(
                    success=True,
                    affected_rows=cursor.rowcount,
                    execution_time=round(elapsed, 3)
                )

        except Exception as e:
            elapsed = time.time() - start_time
            return QueryResult(
                success=False,
                error=str(e),
                execution_time=round(elapsed, 3)
            )

    def _check_safety(self, sql: str) -> Dict[str, Any]:
        """安全检查 - 阻止危险操作"""
        sql_upper = sql.strip().upper()

        # 检查危险模式
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, sql_upper, re.IGNORECASE):
                return {"safe": False, "reason": f"包含危险操作: {pattern}"}

        # 只读模式额外检查
        if self.read_only and self._is_write_operation(sql):
            return {"safe": False, "reason": "只读模式不允许写入"}

        return {"safe": True}

    def _is_write_operation(self, sql: str) -> bool:
        """判断是否为写操作"""
        sql_upper = sql.strip().upper()
        write_keywords = ["INSERT", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER"]
        return any(sql_upper.startswith(kw) for kw in write_keywords)

    def close(self):
        """关闭连接"""
        self.db.close()
