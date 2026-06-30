"""API 请求/响应模型"""
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field


class PaginatedQuery(BaseModel):
    """分页查询参数"""
    page: int = Field(1, ge=1)
    page_size: int = Field(25, ge=1, le=1000)
    sort_by: Optional[str] = None
    sort_order: str = Field("asc", pattern="^(asc|desc)$")
    search: Optional[str] = None


class InsertRowRequest(BaseModel):
    """插入行请求"""
    data: Dict[str, Any]


class UpdateRowRequest(BaseModel):
    """更新行请求"""
    data: Dict[str, Any]


class SQLQueryRequest(BaseModel):
    """SQL 查询请求"""
    sql: str = Field(..., min_length=1, max_length=10000)


class APIResponse(BaseModel):
    """通用 API 响应"""
    success: bool
    data: Any = None
    error: Optional[str] = None
    message: Optional[str] = None


class TableInfo(BaseModel):
    """表信息"""
    name: str
    row_count: int = 0


class DatabaseInfo(BaseModel):
    """数据库信息"""
    path: str
    file_size: int
    file_size_mb: float
    table_count: int
    total_rows: int
    tables: List[str]
