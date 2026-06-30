"""应用配置管理"""
import os
from typing import Optional, List


class Settings:
    """应用配置类，支持环境变量和默认值"""

    def __init__(self):
        self.port: int = int(os.environ.get("SQLITE_CONSOLE_PORT", "8080"))
        self.host: str = os.environ.get("SQLITE_CONSOLE_HOST", "127.0.0.1")
        self.password: Optional[str] = os.environ.get("SQLITE_CONSOLE_PASSWORD")
        self.read_only: bool = os.environ.get("SQLITE_CONSOLE_READ_ONLY", "false").lower() == "true"
        self.page_size: int = int(os.environ.get("SQLITE_CONSOLE_PAGE_SIZE", "25"))
        self.query_timeout: int = int(os.environ.get("SQLITE_CONSOLE_QUERY_TIMEOUT", "30"))
        self.db_path: Optional[str] = os.environ.get("SQLITE_CONSOLE_DB_PATH")
        db_paths_raw = os.environ.get("SQLITE_CONSOLE_DB_PATHS", "")
        self.db_paths: List[str] = [p.strip() for p in db_paths_raw.split(",") if p.strip()] if db_paths_raw else []
        self.base_path: str = os.environ.get("SQLITE_CONSOLE_BASE_PATH", "/")
        self.log_file: Optional[str] = os.environ.get("SQLITE_CONSOLE_LOG_FILE")
        self._validate()

    def _validate(self):
        """验证配置有效性"""
        if not (1 <= self.port <= 65535):
            raise ValueError(f"无效端口号: {self.port}")
        if self.page_size < 1 or self.page_size > 1000:
            raise ValueError(f"无效页面大小: {self.page_size}")

    @property
    def databases(self) -> List[dict]:
        """获取数据库配置列表"""
        dbs = []
        if self.db_path:
            dbs.append({"name": "default", "path": self.db_path})
        for p in self.db_paths:
            dbs.append({"name": p.split("/")[-1].replace(".db", ""), "path": p})
        return dbs
