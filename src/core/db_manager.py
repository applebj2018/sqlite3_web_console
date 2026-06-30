"""SQLite 数据库连接管理器 - 核心层"""
import sqlite3
import os
from typing import Optional, Any, List, Dict


class DatabaseManager:
    """SQLite 数据库连接管理器

    支持:
    - 只读/读写模式
    - 字典行返回
    - 连接复用
    - 参数化查询
    """

    def __init__(self, db_path: str, read_only: bool = False):
        """初始化数据库连接

        Args:
            db_path: SQLite 数据库文件路径
            read_only: 是否只读模式

        Raises:
            FileNotFoundError: 数据库文件不存在
        """
        db_path = str(db_path)
        if not os.path.exists(db_path):
            if read_only:
                raise FileNotFoundError(f"数据库文件不存在: {db_path}")
            # 写入模式: 不预创建目录，由 sqlite3 在 get_connection 时处理
            parent = os.path.dirname(db_path)
            if parent and not os.path.exists(parent):
                try:
                    os.makedirs(parent, exist_ok=True)
                except OSError:
                    raise FileNotFoundError(f"数据库路径无效: {db_path}")

        self.db_path = db_path
        self.read_only = read_only
        self._connection: Optional[sqlite3.Connection] = None

    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接（单例模式）"""
        if self._connection is None:
            # Python 3.11+ 不暴露 OPEN_READONLY 常量，直接使用 URI mode 字符串
            # rwc = read-write + create if not exists
            mode = "ro" if self.read_only else "rwc"
            self._connection = sqlite3.connect(f"file:{self.db_path}?mode={mode}", uri=True)
            self._connection.row_factory = sqlite3.Row
            # 启用外键支持
            if not self.read_only:
                self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection

    @property
    def connection(self) -> sqlite3.Connection:
        """连接属性访问器"""
        return self.get_connection()

    def execute_query(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """执行查询并返回字典列表

        Args:
            sql: SQL 查询语句
            params: 参数元组

        Returns:
            查询结果字典列表
        """
        conn = self.get_connection()
        cursor = conn.execute(sql, params)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def execute_update(self, sql: str, params: tuple = ()) -> int:
        """执行更新操作

        Args:
            sql: SQL 更新语句
            params: 参数元组

        Returns:
            受影响的行数
        """
        if self.read_only:
            raise PermissionError("只读模式不允许写入操作")
        conn = self.get_connection()
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.rowcount

    def close(self):
        """关闭数据库连接"""
        if self._connection:
            self._connection.close()
            self._connection = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
