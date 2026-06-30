"""FastAPI 路由定义 - REST API 端点"""
from typing import Optional
import logging
from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import StreamingResponse
import csv
import io

from src.service.table_service import TableService
from src.service.row_service import RowService
from src.service.query_service import QueryService
from src.service.export_service import ExportService
from src.api.models import PaginatedQuery, InsertRowRequest, UpdateRowRequest, SQLQueryRequest


logger = logging.getLogger(__name__)


def create_db_router(db_path: str, read_only: bool = False, page_size: int = 25) -> APIRouter:
    """为指定数据库创建路由

    Args:
        db_path: 数据库路径
        read_only: 是否只读模式
        page_size: 默认每页行数

    Returns:
        配置好的 APIRouter
    """
    router = APIRouter()
    table_svc = TableService(db_path)
    row_svc = RowService(db_path, read_only=read_only, page_size=page_size)
    query_svc = QueryService(db_path, read_only=read_only)
    export_svc = ExportService(db_path)

    @router.get("/info")
    async def get_db_info():
        """获取数据库概览信息"""
        return table_svc.get_database_overview()

    @router.get("/tables")
    async def list_tables():
        """列出所有表（带行数统计）"""
        return table_svc.list_tables(with_counts=True)

    @router.get("/tables/{table_name}/schema")
    async def get_table_schema(table_name: str):
        """获取表结构定义"""
        schema = table_svc.get_table_detail(table_name)
        if not schema:
            raise HTTPException(status_code=404, detail=f"表不存在: {table_name}")
        return schema

    @router.get("/tables/{table_name}/rows")
    async def get_table_rows(
        table_name: str,
        page: int = Query(1, ge=1),
        page_size: int = Query(25, ge=1, le=1000),
        sort_by: Optional[str] = None,
        sort_order: str = Query("asc"),
        search: Optional[str] = None
    ):
        """分页获取表数据"""
        result = row_svc.query_rows(
            table_name=table_name,
            page=page,
            page_size=page_size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search
        )
        if not result.get("success", True):
            raise HTTPException(status_code=400, detail=result.get("error", "查询失败"))
        return result

    @router.post("/tables/{table_name}/rows")
    async def insert_table_row(table_name: str, req: InsertRowRequest):
        """插入新行"""
        if read_only:
            raise HTTPException(status_code=403, detail="只读模式不允许写入")
        result = row_svc.insert_row(table_name, req.data)
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error", "插入失败"))
        return result

    @router.patch("/tables/{table_name}/rows/{row_id}")
    async def update_table_row(table_name: str, row_id: int, req: UpdateRowRequest):
        """更新行数据"""
        if read_only:
            raise HTTPException(status_code=403, detail="只读模式不允许写入")
        result = row_svc.update_row(table_name, row_id, req.data)
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error", "更新失败"))
        return result

    @router.delete("/tables/{table_name}/rows/{row_id}")
    async def delete_table_row(table_name: str, row_id: int):
        """删除行"""
        if read_only:
            raise HTTPException(status_code=403, detail="只读模式不允许写入")
        result = row_svc.delete_row(table_name, row_id)
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error", "删除失败"))
        return result

    @router.post("/query")
    async def execute_query(req: SQLQueryRequest):
        """执行自定义 SQL 查询"""
        result = query_svc.execute(req.sql)
        if not result.get("success", True):
            raise HTTPException(status_code=400, detail=result.get("error", "查询失败"))
        return result

    @router.get("/tables/{table_name}/export")
    async def export_table(
        table_name: str,
        format: str = Query("csv", pattern="^(csv|json|sql)$"),
        limit: int = Query(10000, ge=1, le=100000)
    ):
        """导出数据"""
        schema = table_svc.get_table_detail(table_name)
        if not schema:
            raise HTTPException(status_code=404, detail=f"表不存在: {table_name}")

        if format == "csv":
            data = export_svc.export_csv(table_name, limit=limit)
            return StreamingResponse(
                io.BytesIO(data.encode("utf-8")),
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename={table_name}.csv"}
            )
        elif format == "json":
            data = export_svc.export_json(table_name, limit=limit)
            return StreamingResponse(
                io.BytesIO(data.encode("utf-8")),
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename={table_name}.json"}
            )
        else:
            data = export_svc.export_sql(table_name, limit=limit)
            return StreamingResponse(
                io.BytesIO(data.encode("utf-8")),
                media_type="text/plain",
                headers={"Content-Disposition": f"attachment; filename={table_name}.sql"}
            )

    @router.on_event("shutdown")
    async def cleanup():
        """关闭时清理资源"""
        table_svc.close()
        row_svc.close()
        query_svc.close()
        export_svc.close()

    return router
