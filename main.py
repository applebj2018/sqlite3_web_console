"""SQLite Web Console 主入口"""
import sys
import os
import argparse
import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from src.config.settings import Settings
from src.api.middleware import AuthMiddleware, LoggingMiddleware, ReadOnlyMiddleware
from src.api.routes import create_db_router


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="SQLite Web Console")
    parser.add_argument("db_path", nargs="?", help="SQLite 数据库文件路径")
    parser.add_argument("--host", default=None, help="监听地址")
    parser.add_argument("--port", type=int, default=None, help="监听端口")
    parser.add_argument("--password", default=None, help="访问密码")
    parser.add_argument("--read-only", action="store_true", help="只读模式")
    parser.add_argument("--base-path", default=None, help="URL 路径前缀")
    parser.add_argument("--log-file", default=None, help="日志文件路径")
    return parser.parse_args()


def create_app(settings: Settings) -> FastAPI:
    """创建并配置 FastAPI 应用

    Args:
        settings: 应用配置

    Returns:
        配置好的 FastAPI 实例
    """
    app = FastAPI(
        title="SQLite Web Console",
        description="轻量级 SQLite 数据库 Web 管理界面",
        version="0.1.0"
    )

    # 配置中间件
    if settings.password:
        app.add_middleware(AuthMiddleware, password=settings.password)
    app.add_middleware(LoggingMiddleware)
    if settings.read_only:
        app.add_middleware(ReadOnlyMiddleware, read_only=True)

    # CORS 支持
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"]
    )

    base_path = settings.base_path or "/"
    api_prefix = f"{base_path}api"

    # 注册数据库路由
    databases = settings.databases
    if not databases:
        raise ValueError("未配置数据库路径。请通过 SQLITE_CONSOLE_DB_PATH 环境变量或命令行参数指定。")

    for db in databases:
        db_name = db["name"]
        db_path = db["path"]
        if not os.path.exists(db_path):
            logging.warning(f"数据库文件不存在，跳过: {db_path}")
            continue

        if len(databases) == 1:
            # 单数据库模式: 路由挂载到 /api
            router = create_db_router(db_path, settings.read_only, settings.page_size)
            app.include_router(router, prefix=api_prefix)
        else:
            # 多数据库模式: 路由挂载到 /api/{db_name}
            router = create_db_router(db_path, settings.read_only, settings.page_size)
            app.include_router(router, prefix=f"{api_prefix}/{db_name}")

    # 静态文件服务
    ui_dir = Path(__file__).parent / "ui"
    if ui_dir.exists():
        app.mount(f"{base_path}static", StaticFiles(directory=str(ui_dir)), name="static")

    # 首页路由
    index_path = ui_dir / "index.html"
    if index_path.exists():
        @app.get(base_path.rstrip("/") + "/")
        async def serve_index():
            return FileResponse(str(index_path))

        @app.get(base_path.rstrip("/") + "/{full_path:path}")
        async def serve_spa(full_path: str):
            """SPA 路由 fallback"""
            file_path = ui_dir / full_path
            if file_path.exists() and file_path.is_file():
                return FileResponse(str(file_path))
            return FileResponse(str(index_path))

    # 健康检查
    @app.get("/health")
    async def health():
        return {"status": "ok", "databases": [d["name"] for d in databases]}

    return app


def main():
    """主入口函数"""
    args = parse_args()

    # 命令行参数优先于环境变量
    if args.db_path:
        os.environ.setdefault("SQLITE_CONSOLE_DB_PATH", args.db_path)
    if args.host:
        os.environ.setdefault("SQLITE_CONSOLE_HOST", args.host)
    if args.port:
        os.environ.setdefault("SQLITE_CONSOLE_PORT", str(args.port))
    if args.password:
        os.environ.setdefault("SQLITE_CONSOLE_PASSWORD", args.password)
    if args.read_only:
        os.environ.setdefault("SQLITE_CONSOLE_READ_ONLY", "true")
    if args.base_path:
        os.environ.setdefault("SQLITE_CONSOLE_BASE_PATH", args.base_path)
    if args.log_file:
        os.environ.setdefault("SQLITE_CONSOLE_LOG_FILE", args.log_file)

    settings = Settings()

    # 配置日志
    log_level = logging.INFO
    log_handlers = [logging.StreamHandler(sys.stdout)]
    if settings.log_file:
        log_handlers.append(logging.FileHandler(settings.log_file))
    logging.basicConfig(level=log_level, handlers=log_handlers,
                        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    logger = logging.getLogger(__name__)
    logger.info(f"启动 SQLite Web Console")
    logger.info(f"数据库: {settings.databases}")
    logger.info(f"地址: http://{settings.host}:{settings.port}{settings.base_path}")
    if settings.read_only:
        logger.info("模式: 只读")
    if settings.password:
        logger.info("认证: 已启用")

    app = create_app(settings)

    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info"
    )


if __name__ == "__main__":
    main()
